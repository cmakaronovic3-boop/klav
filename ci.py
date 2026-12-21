"""Сборка APK в GitHub Actions: python ci.py"""
import os
import shutil
import subprocess
from pathlib import Path

SDK = Path.home() / '.buildozer/android/platform/android-sdk'
SYSTEM_TOOLS = Path(os.environ['ANDROID_HOME']) / 'cmdline-tools/latest'
APT = ('git zip unzip openjdk-17-jdk autoconf automake libtool libltdl-dev pkg-config '
       'zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev').split()

# Gradle требует Java 17, а на раннере по умолчанию 11
os.environ['JAVA_HOME'] = os.environ['JAVA_HOME_17_X64']
os.environ['PATH'] = os.environ['JAVA_HOME'] + '/bin:' + os.environ['PATH']


def run(*cmd, **kw):
    print('+', *cmd, flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


run('sudo', 'apt-get', 'update')
run('sudo', 'apt-get', 'install', '-y', *APT)
run('pip', 'install', 'buildozer==1.5.0', 'cython<3', 'setuptools', 'fonttools')
run('python', 'mkfont.py')

# buildozer ищет sdkmanager в tools/bin и сам тянет build-tools rc, которых нет,
# поэтому ставим SDK заранее
shutil.copytree(SYSTEM_TOOLS, SDK / 'tools', dirs_exist_ok=True)
manager = SDK / 'tools/bin/sdkmanager'
run(manager, f'--sdk_root={SDK}', '--licenses', input=b'y\n' * 100)
run(manager, f'--sdk_root={SDK}', 'platform-tools', 'platforms;android-33', 'build-tools;34.0.0')

run('buildozer', '-v', 'android', 'debug')
