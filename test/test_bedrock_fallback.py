from unittest.mock import MagicMock
from botocore.exceptions import ClientError
from kegal.llm.llm_bedrock import LlmBedrock

OK = {"usage": {"inputTokens": 1, "outputTokens": 1}, "stopReason": "end_turn",
      "output": {"message": {"content": [{"text": 'Ecco:\n```json\n{"a": 1}\n```'}]}}}


def _llm(side_effect):
    llm = LlmBedrock.__new__(LlmBedrock)
    llm.model = "m"
    llm.client = MagicMock(converse=MagicMock(side_effect=side_effect))
    return llm


def _body():
    return {"modelId": "m", "messages": [], "system": [{"text": "s"}],
            "outputConfig": {"textFormat": {"structure": {"jsonSchema": {"schema": "{}"}}}}}


def _err(code, msg):
    return ClientError({"Error": {"Code": code, "Message": msg}}, "Converse")


def test_fallback_on_schema_too_complex():
    llm = _llm([_err("ValidationException", "Schema is too complex: more than 24 optional parameters"), OK])
    assert llm._get_response(_body()).json_output == {"a": 1}
    retry = llm.client.converse.call_args_list[1].kwargs
    assert "outputConfig" not in retry and len(retry["system"]) == 2


def test_other_errors_still_raise():
    import pytest
    llm = _llm([_err("ThrottlingException", "schema")])
    with pytest.raises(RuntimeError):
        llm._get_response(_body())
