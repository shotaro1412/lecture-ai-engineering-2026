"""第6回: MCPを経由した実モデルの回答と、ツール結果（外部本文は抜粋）を記録する。

uv run python scripts/verify_mcp_tools.py
成功済みのケースは再実行しない。APIキーはGEMINI_API_KEYで渡す。
"""
from contextlib import redirect_stdout
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx
from google.genai.types import HttpRetryOptions
from pydantic_ai.messages import ToolCallPart, ToolReturnPart, RetryPromptPart
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider
from pydantic_ai.usage import UsageLimits
from app import mcp_agent
from app.config import MODEL, get_api_key

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'lectures/06/verification'
CASES=[
 ('levels','local','AIE2026の講座の宿題にある「3レベル」とは何ですか？'),
 ('summary','local','第2回では何を学びますか？'),
 ('quiz_valid','local','第2回のクイズを1問作って。答えはまだ見せないで。'),
 ('quiz_invalid','local','第99回のクイズを作って'),
 ('fetch','fetch','https://modelcontextprotocol.io/ の冒頭を日本語で3行に要約して'),
 ('aws','all','AWSのドキュメントを検索して、Amazon S3のバージョニングを2行で説明して'),
]


def model():
    # この端末では既定httpx2経路がタイムアウトしたため、SDK対応のhttpxを指定。
    return GoogleModel(MODEL,provider=GoogleProvider(api_key=get_api_key(),
        http_client=httpx.AsyncClient(timeout=90),
        retry_options=HttpRetryOptions(attempts=3,initial_delay=2,max_delay=8)))


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    all_servers=mcp_agent.read_config()
    configs={}
    for stage,names in [('local',['glossary']),('fetch',['glossary','fetch']),('all',list(all_servers))]:
        path=OUT/f'config_{stage}.json'
        path.write_text(json.dumps({'mcpServers':{n:all_servers[n] for n in names}},ensure_ascii=False,indent=2)+'\n')
        configs[stage]=path
    dest=OUT/'live_results.json'
    result=json.loads(dest.read_text()) if dest.exists() else {
        'model':MODEL,'temperature':0,'client_source_sha256':hashlib.sha256((ROOT/'app/mcp_agent.py').read_bytes()).hexdigest(),
        'runs':[]}
    if result['model']!=MODEL or result['client_source_sha256']!=hashlib.sha256((ROOT/'app/mcp_agent.py').read_bytes()).hexdigest():
        raise ValueError('モデルまたはクライアントコードが保存済み条件と異なります。')
    done={r['id'] for r in result['runs'] if r.get('status')=='success'}
    for cid,stage,question in CASES:
        if cid in done:continue
        row={'id':cid,'stage':stage,'question':question,'started_at':datetime.now(timezone.utc).isoformat()}
        started=perf_counter()
        try:
            target=mcp_agent.build_mcp_agent(configs[stage])
            run=target.run_sync(question,model=model(),model_settings={'temperature':0},
                                usage_limits=UsageLimits(request_limit=8,tool_calls_limit=12))
            events=[]
            for message in run.all_messages():
                for part in message.parts:
                    if isinstance(part,ToolCallPart):events.append({'kind':'call','name':part.tool_name,'args':part.args_as_dict()})
                    elif isinstance(part,ToolReturnPart):
                        content=str(part.content)
                        event={'kind':'return','name':part.tool_name,'content':content}
                        if not part.tool_name.startswith('glossary_'):
                            event.update(content=content[:300],content_excerpt=True,
                                         content_chars=len(content),content_sha256=hashlib.sha256(content.encode()).hexdigest())
                        events.append(event)
                    elif isinstance(part,RetryPromptPart):events.append({'kind':'error','name':part.tool_name,'content':str(part.content)})
            text=io.StringIO()
            with redirect_stdout(text):mcp_agent.print_trace(run)
            row.update(status='success',answer=run.output,usage=asdict(run.usage),events=events,trace=text.getvalue())
        except Exception as error:
            row.update(status='error',error=(type(error).__name__+': '+str(error)).replace(get_api_key(),'[REDACTED]')[:1200])
        row['seconds']=round(perf_counter()-started,3)
        result['runs'].append(row)
        dest.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str))
        print(cid,row['status'],row.get('error',''),flush=True)


if __name__=='__main__':main()
