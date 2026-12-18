import time, json, uuid, math
from datetime import datetime, timezone

def observe(chunks, model, sink, quality=lambda text: None, parent=None):
    """Wrap a synchronous iterable of text deltas without storing their content."""
    start = time.monotonic()
    row = dict(id=uuid.uuid4().hex, parent=parent, model=model,
               timestamp=datetime.now(timezone.utc).isoformat(), status='cancelled',
               chunks=0, first_ms=None, score=None)
    parts = []
    try:
        for part in chunks:
            if not part:
                continue
            if not parts:
                row['first_ms'] = (time.monotonic()-start)*1000
            parts.append(part)
            row['chunks'] += 1
            yield part
        score = quality(''.join(parts))
        if score is not None and not 0 <= score <= 1:
            raise ValueError('Quality must be in [0,1]')
        row.update(score=score, status='ok')
    except Exception as exc:
        row.update(status='error', error=type(exc).__name__)
        raise
    finally:
        row['duration_ms'] = (time.monotonic()-start)*1000
        sink.write(json.dumps(row)+'\n')
        sink.flush()

def read(lines):
    records, bad = [], 0
    for line in lines:
        try:
            item = json.loads(line)
            if not isinstance(item,dict) or item['status'] not in ('ok','error','cancelled'):
                raise ValueError()
            if not all(isinstance(item[k],str) and item[k] for k in ('model','id','timestamp')):
                raise ValueError()
            datetime.fromisoformat(item['timestamp'])
            for key in ('duration_ms','first_ms','score','chunks'):
                v = item[key]
                if v is None and key in ('first_ms','score'):
                    continue
                if not math.isfinite(v) or v<0 or (key=='score' and v>1):
                    raise ValueError()
            records.append(item)
        except (ValueError,TypeError,KeyError,OverflowError):
            bad += 1
    return records,bad
