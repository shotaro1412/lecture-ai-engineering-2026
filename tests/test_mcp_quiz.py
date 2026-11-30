"""クイズの入出力と、実際のstdio MCPでの実行エラーを検証する。API不要。"""
import asyncio
import json
import sys

import pytest
from fastmcp import Client
from pydantic_ai.mcp import StdioTransport

from app import tools


def test_quiz_answer_comes_from_requested_lecture():
    quiz = json.loads(tools.make_quiz(2))
    terms = [term for term in tools.load_glossary() if term['lecture'] == 2]
    assert quiz['lecture'] == 2
    assert any(quiz['question'] == f'「{term["term"]}」の意味は？' and quiz['answer'] == term['definition'] for term in terms)


@pytest.mark.parametrize('lecture', [0, -1, 99, True, 2.5, '2'])
def test_invalid_round_has_actionable_message(lecture):
    with pytest.raises(ValueError) as exc:
        tools.make_quiz(lecture)
    assert 'lecture=' in str(exc.value)
    assert '第2回' in str(exc.value)
    assert '指定し直す' in str(exc.value)


def test_real_stdio_roundtrip_returns_quiz_and_flagged_error():
    async def run():
        # sys.executableで固定環境を使う。偽のサーバーや直接の関数呼び出しではない。
        transport = StdioTransport(sys.executable, ['-m', 'app.mcp_server'])
        async with Client(transport, mode='legacy') as client:
            names = {tool.name for tool in await client.list_tools()}
            assert {'search_glossary', 'get_lecture_summary', 'make_quiz'} <= names
            ok = await client.call_tool('make_quiz', {'lecture': 2})
            assert not ok.is_error
            text = '\n'.join(part.text for part in ok.content if hasattr(part, 'text'))
            assert json.loads(text)['lecture'] == 2
            bad = await client.call_tool('make_quiz', {'lecture': 99}, raise_on_error=False)
            assert bad.is_error
            text = '\n'.join(part.text for part in bad.content if hasattr(part, 'text'))
            assert 'lecture=99' in text and '第2回' in text
            # 失敗後もサーバーが生きている。
            again = await client.call_tool('get_lecture_summary', {'lecture': 2})
            assert not again.is_error
    asyncio.run(run())
