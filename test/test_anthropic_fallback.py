import io, json
from unittest.mock import MagicMock
from kegal.llm.llm_anthropic import LlmAnthropic

ERR = Exception('ValidationException: tool_choice: type "tool" and "any" are not supported for this model.')


def _resp(content):
    body = json.dumps({"usage": {"input_tokens": 1, "output_tokens": 1}, "content": content})
    return {"body": io.BytesIO(body.encode())}


def _llm(side_effect):
    llm = LlmAnthropic.__new__(LlmAnthropic)
    llm.model, llm.anthropic_version = "m", "v"
    llm.client = MagicMock(invoke_model=MagicMock(side_effect=side_effect))
    return llm


def _body():
    return {"messages": [], "tool_choice": {"type": "tool", "name": "x"}}


def test_retry_with_auto_tool_use():
    llm = _llm([ERR, _resp([{"type": "tool_use", "name": "json_output", "input": {"a": 1}}])])
    from kegal.llm.llm_model import DEFAULT_JSON_OUTPUT_NAME as N
    llm.client.invoke_model.side_effect = [ERR, _resp([{"type": "tool_use", "name": N, "input": {"a": 1}}])]
    assert llm._get_aws_response(_body()).json_output == {"a": 1}
    sent = json.loads(llm.client.invoke_model.call_args_list[1].kwargs["body"])
    assert sent["tool_choice"] == {"type": "auto"}


def test_retry_with_json_in_text():
    llm = _llm([ERR, _resp([{"type": "text", "text": '```json\n{"a": 2}\n```'}])])
    assert llm._get_aws_response(_body()).json_output == {"a": 2}


def test_other_errors_still_raise():
    import pytest
    with pytest.raises(RuntimeError):
        _llm([Exception("Throttling")])._get_aws_response(_body())
