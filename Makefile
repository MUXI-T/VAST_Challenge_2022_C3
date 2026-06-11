# ==========================================================
# work4 · VAST Challenge 2022 MC3 · 统一流水线入口（Makefile）
#
# 两条链路：
#   1) make all       ：data-cleaning 6 个 step 脚本 + visualization/build_data.py
#   2) make frontend  ：仅跑 visualization/build_data.py（数据已就绪）
#
# 其它目标：
#   make serve       ：在仓库根目录启动本地 HTTP 服务（端口 8765）
#   make clean       ：清空 visualization/data 与 visualization/screenshots
#   make help        ：打印可用目标
#
# 平台说明：Windows 优先使用仓库根目录的 run_all.bat；
#          Linux/macOS 优先使用本 Makefile。
# ==========================================================

PYTHON ?= python
ROOT   := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
DC     := $(ROOT)/data-cleaning
VIS    := $(ROOT)/visualization
PORT   ?= 8765

.PHONY: help all frontend serve clean

help:
	@echo "Usage:"
	@echo "  make all       - Run data cleaning step1~6 + build_data.py"
	@echo "  make frontend  - Run only build_data.py (data already cleaned)"
	@echo "  make serve     - Start local HTTP server at port $(PORT)"
	@echo "  make clean     - Remove generated visualization JSON and screenshots"

all:
	@echo "=== [1/2] data-cleaning step1~6 ==="
	@cd $(DC) && $(PYTHON) scripts/step1_static_tables.py
	@cd $(DC) && $(PYTHON) scripts/step2_financial_journal.py
	@cd $(DC) && $(PYTHON) scripts/step3_status_logs.py
	@cd $(DC) && $(PYTHON) scripts/step4_job_transitions.py
	@cd $(DC) && $(PYTHON) scripts/step5_checkin_journal.py
	@cd $(DC) && $(PYTHON) scripts/step6_employer_metrics.py
	@echo "=== [2/2] visualization build_data ==="
	@cd $(VIS) && $(PYTHON) build_data.py
	@echo "Done. Next: make serve"

frontend:
	@cd $(VIS) && $(PYTHON) build_data.py

serve:
	@echo "Open: http://localhost:$(PORT)/visualization/index.html"
	@cd $(ROOT) && $(PYTHON) -m http.server $(PORT)

clean:
	@rm -f $(VIS)/data/*.json
	@rm -f $(VIS)/screenshots/*.png
	@echo "Cleaned visualization/data and visualization/screenshots. Run 'make all' to regenerate."
