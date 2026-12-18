# 2026-12-14 Dependency Version Management

原则上只声明依赖的稳定版本号，具体的小版本号交给锁文件去处理。

这里的稳定版本号是指遵循 SemVer 2 的 major 版本，或者比如说 0.minor.patch 的 0.minor 版本。有些项目可能有特别的约定规则，并不遵循 SemVer 2，但原则上仍然只声明稳定版本号，具体的小版本号交给锁文件去处理。
