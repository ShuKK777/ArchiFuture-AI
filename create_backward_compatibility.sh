#!/bin/bash

# 向后兼容性脚本
# 如果有代码仍然引用旧的根目录路径，可以运行此脚本创建符号链接

echo "创建向后兼容的符号链接..."

# 创建符号链接指向新的工具位置
if [ ! -e "AnyDoor" ]; then
    ln -s ArchiFuture/tools/editing/anydoor AnyDoor
    echo "✅ 创建 AnyDoor -> ArchiFuture/tools/editing/anydoor"
fi

if [ ! -e "BoxDiff" ]; then
    ln -s ArchiFuture/tools/generation/boxdiff BoxDiff
    echo "✅ 创建 BoxDiff -> ArchiFuture/tools/generation/boxdiff"
fi

if [ ! -e "GroundingDINO" ]; then
    ln -s ArchiFuture/tools/detection/grounding_dino GroundingDINO
    echo "✅ 创建 GroundingDINO -> ArchiFuture/tools/detection/grounding_dino"
fi

if [ ! -e "Inpaint-Anything" ]; then
    ln -s ArchiFuture/tools/optimization/inpaint_anything Inpaint-Anything
    echo "✅ 创建 Inpaint-Anything -> ArchiFuture/tools/optimization/inpaint_anything"
fi

if [ ! -e "instruct-pix2pix" ]; then
    ln -s ArchiFuture/tools/editing/instruct_pix2pix instruct-pix2pix
    echo "✅ 创建 instruct-pix2pix -> ArchiFuture/tools/editing/instruct_pix2pix"
fi

if [ ! -e "LLM-groundedDiffusion" ]; then
    ln -s ArchiFuture/tools/generation/llm_grounded LLM-groundedDiffusion
    echo "✅ 创建 LLM-groundedDiffusion -> ArchiFuture/tools/generation/llm_grounded"
fi

echo ""
echo "符号链接创建完成！"
echo "注意：这些符号链接仅用于向后兼容，建议更新代码以使用新的路径。"
echo ""
echo "要删除这些符号链接，请运行:"
echo "rm AnyDoor BoxDiff GroundingDINO Inpaint-Anything instruct-pix2pix LLM-groundedDiffusion"
