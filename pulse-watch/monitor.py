import time,psutil as ps

def snapshot():
    rows={}
    for p in ps.process_iter():
        try:
            with p.oneshot():
                cpu=p.cpu_times()
                io=p.io_counters() if hasattr(p,'io_counters') else None
                rows[(p.pid,p.create_time())]=(p.name(),cpu.user+cpu.system,p.memory_info().rss,
                    io.read_bytes+io.write_bytes if io else None)
        except (ps.Error,OSError):
            continue
    net=ps.net_io_counters()
    disk=ps.disk_io_counters()
    return time.monotonic(),rows,net.bytes_sent+net.bytes_recv if net else None,disk.read_bytes+disk.write_bytes if disk else None

def rate(a,b,elapsed):
    return round((b-a)/elapsed/1048576,3) if a is not None and b is not None and b>=a else None

def sample(seconds=1):
    ps.cpu_percent()
    start,old,net,disk=snapshot()
    time.sleep(seconds)
    end,new,n2,d2=snapshot()
    elapsed=end-start
    rows=[]
    for key,(name,cpu,ram,io) in new.items():
        if key in old:
            rows.append({'PID':key[0],'Application':name,'CPU %':round(max(0,cpu-old[key][1])*100/elapsed,1),
                         'RAM MiB':round(ram/1048576,1),'I/O MiB/s':rate(old[key][3],io,elapsed)})
    return {'CPU %':ps.cpu_percent(),'Memory %':ps.virtual_memory().percent,
            'Network MiB/s':rate(net,n2,elapsed),'Disk MiB/s':rate(disk,d2,elapsed)},rows
