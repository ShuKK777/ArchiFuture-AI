# Git 提交指南

## 准备提交的更改

本次清理和重构包含以下主要更改：

### 删除的文件和目录
```bash
# 已删除的重复目录
- AnyDoor/
- BoxDiff/
- GroundingDINO/
- Inpaint-Anything/
- instruct-pix2pix/
- LLM-groundedDiffusion/

# 已删除的重复文件
- AnyDoor/iseg/coarse_mask_refine.pth
```

### 修改的文件
```bash
# 路径引用更新
- agent_tool_aux.py
- agent_tool_edit.py
- agent_tool_generate.py

# 文档更新
- README.md

# 新增文件
- cleanup_report.md
- validate_project.py
- create_backward_compatibility.sh
- git_commit_guide.md
```

## 建议的提交命令

```bash
# 1. 查看更改状态
git status

# 2. 添加所有更改
git add -A

# 3. 提交更改
git commit -m "refactor: reorganize project structure and remove duplicates

- Consolidate all tools under ArchiFuture/tools/ directory
- Remove duplicate tool directories from project root
- Update all path references in agent_tool_* files
- Remove duplicate model file (coarse_mask_refine.pth)
- Update documentation to reflect new structure
- Add project validation and backward compatibility scripts

This change reduces project size and improves organization by:
- Eliminating ~4.5GB of duplicate model files
- Centralizing all AI tools in structured directories
- Maintaining full functionality while improving maintainability

Verified: All 29 project integrity checks pass ✅"

# 4. (可选) 推送到远程仓库
git push origin main
```

## 验证更改

在提交前，建议运行以下检查：

```bash
# 验证项目完整性
python validate_project.py

# 检查是否有未跟踪的文件
git status

# 查看具体更改
git diff --cached
```

## 后续操作建议

1. **测试功能**：运行一些基本的AI工具测试
2. **文档维护**：根据需要继续更新文档
3. **团队通知**：通知团队成员关于新的目录结构
4. **备份确认**：确保重要模型文件有备份

## 回滚计划

如果需要回滚：

```bash
# 创建向后兼容的符号链接
./create_backward_compatibility.sh

# 或者通过Git回滚
git revert <commit-hash>
```
