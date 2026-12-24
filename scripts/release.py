import os,re
base='android/app'
# 1) surum numarasi
vc=os.environ.get('VERSION_CODE','1');vn=os.environ.get('VERSION_NAME','1.0.0')
g=open(f'{base}/build.gradle').read()
g=re.sub(r'versionCode\s+\d+',f'versionCode {vc}',g,1)
g=re.sub(r'versionName\s+"[^"]*"',f'versionName "{vn}"',g,1)
# 2) imza
sc='''    signingConfigs {
        release {
            storeFile file(System.getenv("KS_FILE"))
            storePassword System.getenv("KS_PASS")
            keyAlias System.getenv("KS_ALIAS")
            keyPassword System.getenv("KS_PASS")
        }
    }
'''
assert 'buildTypes' in g
g=g.replace('    buildTypes {',sc+'    buildTypes {',1)
i=g.index('buildTypes');j=g.index('release',i)
k=g.index('{',j)+1
g=g[:k]+'\n            signingConfig signingConfigs.release'+g[k:]
open(f'{base}/build.gradle','w').write(g)
# 3) Play politikasi: tam zamanli alarm iznini kaldir
mp=f'{base}/src/main/AndroidManifest.xml'
m=open(mp).read()
if 'xmlns:tools' not in m:
    m=m.replace('<manifest ','<manifest xmlns:tools="http://schemas.android.com/tools" ',1)
rm=''.join(f'    <uses-permission android:name="android.permission.{n}" tools:node="remove"/>\n' for n in ('SCHEDULE_EXACT_ALARM','USE_EXACT_ALARM') if n not in m)
if rm:
    m=m.replace('</manifest>',rm+'</manifest>',1)
open(mp,'w').write(m)
print('release ok',vc,vn)
