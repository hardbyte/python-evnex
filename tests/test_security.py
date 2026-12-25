"""Regression tests for the ways account data or a session could escape."""

import argparse
import asyncio
import json
import logging

import botocore.exceptions
import httpx
import pytest
import respx
from pydantic import ValidationError

from evnex.cli import cmd_logout
from evnex.cli._output import echo
from evnex.errors import (
    EvnexAuthError,
    EvnexConfigurationError,
    ReauthenticationRequiredError,
)

BASE = "https://client-api.evnex.io"


def client_error(code: str) -> botocore.exceptions.ClientError:
    return botocore.exceptions.ClientError(
        {"Error": {"Code": code, "Message": code}}, "Operation"
    )


@respx.mock
async def test_validation_error_does_not_quote_the_response(client):
    respx.get(f"{BASE}/v2/apps/user").respond(
        json={"data": {"id": "not-a-uuid", "email": "victim@example.com"}}
    )

    with pytest.raises(ValidationError) as excinfo:
        await client.get_user_detail()

    assert "victim@example.com" not in str(excinfo.value)
    assert "not-a-uuid" not in str(excinfo.value)
    # Still diagnosable
    assert "data.organisations" in str(excinfo.value)


@respx.mock
async def test_generic_response_validation_error_does_not_quote_it(client):
    respx.get(f"{BASE}/charge-points/cp-1").respond(
        json={"data": {"id": "cp-1", "attributes": {"serial": "SERIAL-123"}}}
    )

    with pytest.raises(ValidationError) as excinfo:
        await client.get_charge_point_detail_v3("cp-1")

    assert "SERIAL-123" not in str(excinfo.value)


@respx.mock
async def test_error_body_is_not_logged_by_default(client, caplog):
    respx.post(f"{BASE}/charge-points/cp-1/commands/set-override").respond(
        400, text="victim@example.com"
    )

    with caplog.at_level(logging.INFO), pytest.raises(httpx.HTTPStatusError):
        await client.set_charge_point_override("cp-1", True)

    assert "HTTP 400" in caplog.text
    assert "victim@example.com" not in caplog.text


@respx.mock
async def test_identifier_cannot_redirect_a_command(client):
    route = respx.route().respond(200)

    await client.set_charge_point_override("../v2/apps/user?x=", True)

    assert route.calls.last.request.url.raw_path == (
        b"/charge-points/..%2Fv2%2Fapps%2Fuser%3Fx%3D/commands/set-override"
    )


@pytest.mark.parametrize("identifier", ["", ".", ".."])
@respx.mock(assert_all_called=False)
async def test_dot_segments_are_rejected(respx_mock, client, identifier):
    route = respx_mock.route().respond(200)

    with pytest.raises(EvnexConfigurationError):
        await client.set_charge_point_override(identifier, True)

    assert not route.called


@pytest.mark.parametrize("code", ["TooManyRequestsException", "InternalErrorException"])
async def test_transient_refresh_failure_keeps_the_session(resumed_auth, code):
    await asyncio.to_thread(resumed_auth._ensure_cognito)
    resumed_auth._cognito.renew_access_token.side_effect = client_error(code)

    with pytest.raises(botocore.exceptions.ClientError):
        await resumed_auth.force_refresh()

    assert resumed_auth.tokens.refresh_token == "refresh-0"


async def test_rejected_refresh_requires_reauthentication(resumed_auth):
    await asyncio.to_thread(resumed_auth._ensure_cognito)
    resumed_auth._cognito.renew_access_token.side_effect = client_error(
        "NotAuthorizedException"
    )

    with pytest.raises(ReauthenticationRequiredError):
        await resumed_auth.force_refresh()


async def test_sign_out_revokes_the_refresh_token(resumed_auth, token_updates):
    await resumed_auth.sign_out()

    revoke = resumed_auth._cognito.client.revoke_token
    assert revoke.call_args.kwargs["Token"] == "refresh-0"
    assert resumed_auth.tokens is None
    assert token_updates == []


@pytest.mark.parametrize(
    "error",
    [
        client_error("UnsupportedTokenTypeException"),
        botocore.exceptions.EndpointConnectionError(endpoint_url="https://x"),
    ],
)
async def test_sign_out_drops_the_session_when_revocation_fails(resumed_auth, error):
    await asyncio.to_thread(resumed_auth._ensure_cognito)
    resumed_auth._cognito.client.revoke_token.side_effect = error

    with pytest.raises(EvnexAuthError):
        await resumed_auth.sign_out()

    assert resumed_auth.tokens is None


def test_logout_deletes_the_cache_even_if_revocation_fails(
    tmp_path, capsys, monkeypatch
):
    async def fail(self):
        raise EvnexAuthError("offline")

    monkeypatch.setattr("evnex.auth.EvnexAuth.sign_out", fail)
    cache = tmp_path / "tokens.json"
    cache.write_text(json.dumps({"access_token": "a", "refresh_token": "r"}))

    asyncio.run(cmd_logout(argparse.Namespace(token_cache=cache)))

    assert not cache.exists()
    assert "Could not revoke" in capsys.readouterr().err


def test_echo_neutralises_escape_sequences(capsys):
    echo("Garage\x1b]0;owned\x07\x1b[2J é 充電\nnext")

    out = capsys.readouterr().out
    assert "\x1b" not in out and "\x07" not in out
    assert "é 充電\nnext" in out
