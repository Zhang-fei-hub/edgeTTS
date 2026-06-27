[app]
# AI 智能配音工坊 - Android 打包配置
title = AI智能配音工坊
package.name = voiceforge
package.domain = com.voiceforge.app
source.dir = ..
source.include_exts = py,png,jpg,kv,atlas,ttf,mp3,wav,ttc,ttf
version = 1.0.0

# Python 依赖
# edge-tts 及其依赖需要 p4a recipes（python-for-android）
# aiohttp = C 扩展库，p4a 已有内置 recipe
requirements = python3,kivy==2.3.1,kivymd==1.2.0,edge-tts==7.2.8,pydub==0.25.1,aiohttp,certifi,async-timeout

# 应用配置
orientation = portrait
fullscreen = 0
window.icon = ../assets/icon.png

# Android 权限
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# Android SDK/NDK 版本
android.api = 33
android.minapi = 26
android.ndk = 25b
android.sdk = 33
android.gradle_dependencies =

# 支持的 CPU 架构（arm64-v8a 覆盖 99% 现代设备）
android.arch = arm64-v8a,armeabi-v7a
android.allow_backup = True

# 启动画面
presplash.color = 1E1E24
android.presplash_color = 1E1E24

# python-for-android 分支（master 更稳定）
p4a.branch = master

# 自定义 p4a 钩子
p4a.hook =

# 启动类
android.entrypoint = org.kivy.android.PythonActivity

# Java 源文件（如需自定义）
android.add_src =

# 签名配置（发布时必须设置）
# android.release = True
# android.keyalias = your-alias
# android.keystore = /path/to/keystore
# android.keystore_password = password
# android.keyalias_password = password

# iOS 预留（buildozer 也支持 iOS，但不推荐）
ios.kivy_ios_url = https://github.com/kivy/kivy-ios
ios.kivy_ios_branch = master

# 日志级别
log_level = 2
warn_on_root = 1

[buildozer]
# buildozer 配置
log_level = 2
warn_on_root = 1

# 使用系统已安装的 SDK/NDK（跳过自动下载，加速构建）
# android.accept_sdk_license = True
# android.skip_update = True
# android.ndk_path = /path/to/android-ndk
# android.sdk_path = /path/to/android-sdk
