[app]
title = برنامج حسابات المحل
package.name = shopapp
package.domain = org.myshop
source.dir = .
source.include_exts = py,png,jpg,kv,ttf
version = 1.0
requirements = python3,kivy==2.3.0,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0
android.archs = arm64-v8a
android.accept_sdk_license = True
android.api = 33
android.minapi = 21

[buildozer]
log_level = 2
warn_on_root = 1
