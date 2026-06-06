.PHONY: install test clean build release help

help: ## 显示帮助信息
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## 安装依赖
	pip install -r requirements.txt --break-system-packages

install-full: ## 安装全部依赖（含 rich、jieba 可选依赖）
	pip install -r requirements.txt rich jieba --break-system-packages

test: ## 运行测试
	python3 -m pytest tests/ -v

test-coverage: ## 运行测试并生成覆盖率报告
	pip install pytest-cov --break-system-packages -q
	python3 -m pytest tests/ --cov=tokencompressor -v

clean: ## 清理构建产物
	rm -rf build/ dist/ *.egg-info/ .pytest_cache/ __pycache__/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

build: clean ## 构建 Python 包
	python3 -m pip install build --break-system-packages -q
	python3 -m build

tc: ## 运行 TokenCompressor CLI
	python3 -m tokencompressor $(ARGS)

tc-file: ## 压缩文件: make tc-file FILE=path/to/file
	python3 -m tokencompressor -f $(FILE)

tc-model: ## 指定模型压缩: make tc-model FILE=path MODEL=glm-5.1
	python3 -m tokencompressor -f $(FILE) -m $(MODEL)

release: clean test build ## 构建发布包
	@echo "✅ 发布包构建完成，位于 dist/ 目录"