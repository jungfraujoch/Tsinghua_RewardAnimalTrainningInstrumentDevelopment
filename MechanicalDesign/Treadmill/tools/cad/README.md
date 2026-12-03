# CAD 工程维护

唯一现行工程在 `Treadmill/TM-120-500/`。直接打开同名 SLDASM，保留旁边的 `parts/` 目录。后续更新同一工程，装配与零件文件名不加版本号。

从 `Treadmill` 目录重开核验现行工程：

```
python tools/cad/bootstrap.py tools/cad/build_treadmill.py verify
```

执行前完成 SolidWorks 会话与文档所有权检查。脚本依赖项目 `.cad-python` 及本机 SolidWorks 技能辅助库。原生文件可直接在 SolidWorks 打开。

从 `Treadmill` 目录运行上面的重开核验命令。`build_treadmill.py` 的建模阶段和带历史版本号的脚本记录了早期构建过程；后续以现行原生文件为编辑基线，无需运行历史构建阶段。
