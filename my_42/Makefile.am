TEST_ARGS =
BIN_PATH ?= $(abs_top_builddir)/src/42sh
OUTPUT_FILE ?= $(CURDIR)/out
OUTPUT_FILE_DETAILS ?= $(CURDIR)/out_details

check-valgrind:
	$(MAKE) check BIN_PATH="$(abs_top_srcdir)/tests/valgrind_wrapper.sh" VALGRIND_SHELL_BIN="$(abs_top_builddir)/src/42sh"

check-local:
	if [ "$(COVERAGE)" = "yes" ]; then \
		lcov --directory "$(abs_top_builddir)" --zerocounters; \
	fi
	BIN_PATH="$(BIN_PATH)" OUTPUT_FILE="$(OUTPUT_FILE)" python3 "$(srcdir)/testsuite.py" $(TEST_ARGS)
	if [ "$(COVERAGE)" = "yes" ]; then \
		failed=0; \
		for src in $(srcdir)/unitary_tests/*.c; do \
			test -f "$$src" || continue; \
			bin="$${src%.c}"; \
			if $(CC) $(CFLAGS) -I$(abs_top_srcdir) -o "$$bin" "$$src" \
				$(abs_top_builddir)/src/builtin/*.o \
				$(abs_top_builddir)/src/parser/*.o \
				$(abs_top_builddir)/src/lexer/*.o \
				$(abs_top_builddir)/src/exec/*.o \
				$(abs_top_builddir)/src/token/*.o; then \
				"$$bin" || failed=1; \
			else \
				failed=1; \
			fi; \
		done; \
		lcov --directory "$(abs_top_builddir)" --capture --output-file "$(abs_top_builddir)/coverage.info"; \
		genhtml "$(abs_top_builddir)/coverage.info" --output-directory "$(abs_top_builddir)/coverage_report" --ignore-errors inconsistent; \
	fi

clean-local:
	@for src in $(srcdir)/unitary_tests/*.c; do \
		test -f "$$src" || continue; \
		rm -f "$${src%.c}"; \
	done
