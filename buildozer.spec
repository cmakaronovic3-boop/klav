[app]
title = Typing Trainer
package.name = typingtrainer
package.domain = org.typing
source.dir = .
source.include_exts = py,ttf
version = 2.0
requirements = python3,kivy==2.3.0
orientation = portrait
fullscreen = 0
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
android.skip_update = True
p4a.branch = v2024.01.21
source.exclude_patterns = ci.py,mkfont.py

[buildozer]
log_level = 2
warn_on_root = 0
