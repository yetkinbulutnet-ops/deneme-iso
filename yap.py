import pycdlib,tarfile,io,time
inittab='''::sysinit:/sbin/openrc sysinit
::sysinit:/sbin/openrc boot
::wait:/sbin/openrc default
%s
::ctrlaltdel:/sbin/reboot
::shutdown:/sbin/openrc shutdown
'''
norm=inittab%'\n'.join(f'tty{n}::respawn:/sbin/getty 38400 tty{n}' for n in range(1,4))
menu=inittab%('tty1::respawn:/usr/local/bin/yb-menu\n'+'\n'.join(f'tty{n}::respawn:/sbin/getty 38400 tty{n}' for n in (2,3)))
F={'etc/.default_boot_services':(b'',0o644),'etc/hostname':(b'yb-deneme\n',0o644),'etc/inittab':(menu.encode(),0o644),'etc/yb-inittab-normal':(norm.encode(),0o644),
 'etc/apk/world':(b'alpine-base\n',0o644),'usr/local/bin/yb-menu':(open('yb-menu','rb').read().replace(b'\r\n',b'\n'),0o755)}
b=io.BytesIO()
with tarfile.open(fileobj=b,mode='w:gz') as t:
    for d in ('etc','etc/apk','usr','usr/local','usr/local/bin'):
        i=tarfile.TarInfo(d); i.type=tarfile.DIRTYPE; i.mode=0o755; i.mtime=int(time.time()); t.addfile(i)
    for n,(c,m) in F.items():
        i=tarfile.TarInfo(n); i.size=len(c); i.mode=m; i.mtime=int(time.time()); t.addfile(i,io.BytesIO(c))
v=b.getvalue()
i=pycdlib.PyCdlib(); i.open('alpine-virt-3.21.0-x86_64.iso')
i.add_fp(io.BytesIO(v),len(v),'/YBAPKOVL.GZ;1',rr_name='yb-deneme.apkovl.tar.gz',joliet_path='/yb-deneme.apkovl.tar.gz')
i.write('yb-deneme.iso'); i.close()
i=pycdlib.PyCdlib(); i.open('yb-deneme.iso'); o=io.BytesIO(); i.get_file_from_iso_fp(o,rr_path='/yb-deneme.apkovl.tar.gz'); assert o.getvalue()==v
r=open('yb-deneme.iso','rb'); r.seek(32769); print(r.read(5)); i.close()
