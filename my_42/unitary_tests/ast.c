#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static int g_pass = 0;
static int g_fail = 0;

typedef struct
{
    const char *name;
    const char *script;
    const char *expected;
} TestCase;

static TestCase tests[] = { { "simple echo", "echo hello",
                              "\n=== AST SHELL ===\n"
                              "└── [FILE]: \"root\"\n"
                              "    └── [ECHO]: \"echo\"\n"
                              "        └── [ARG]: \"hello\"\n"
                              "=================\n\n" },
                            { "echo -E", "echo -E hello\\t",
                              "\n=== AST SHELL ===\n"
                              "└── [FILE]: \"root\"\n"
                              "    └── [ECHO]: \"echo\"\n"
                              "        ├── [OPT]: \"-E\"\n"
                              "        └── [ARG]: \"hello\\t\"\n"
                              "=================\n\n" },
                            { "if else",
                              "if false; then echo no; else echo else_ok; fi",
                              "\n=== AST SHELL ===\n"
                              "└── [FILE]: \"root\"\n"
                              "    ├── [IF]: \"if\"\n"
                              "    │   └── [FALSE]: \"false\"\n"
                              "    ├── [THEN]: \"then\"\n"
                              "    │   └── [ECHO]: \"echo\"\n"
                              "    │       └── [ARG]: \"no\"\n"
                              "    ├── [ELSE]: \"else\"\n"
                              "    │   └── [ECHO]: \"echo\"\n"
                              "    │       └── [ARG]: \"else_ok\"\n"
                              "    └── [FI]: \"fi\"\n"
                              "=================\n\n" },
                            { NULL, NULL, NULL } };

static void strip_ansi(char *str)
{
    char *r = str, *w = str;
    while (*r)
    {
        if (*r == '\033')
        {
            while (*r && *r != 'm')
                r++;
            if (*r)
                r++;
        }
        else
            *w++ = *r++;
    }
    *w = '\0';
}

static char *run_shell_ast(const char *script)
{
    FILE *f = fopen("test.sh", "w");
    assert(f != NULL);
    fprintf(f, "%s\n", script);
    fclose(f);

    int fd[2];
    assert(pipe(fd) != -1);

    pid_t pid = fork();
    assert(pid != -1);

    if (pid == 0)
    {
        close(fd[0]);
        dup2(fd[1], STDOUT_FILENO);
        dup2(fd[1], STDERR_FILENO);
        close(fd[1]);
        const char *bin = getenv("BIN_PATH") ? getenv("BIN_PATH") : "./42sh";
        execlp(bin, bin, "--pretty-print", "test.sh", NULL);
        _exit(1);
    }

    close(fd[1]);
    char *buf = malloc(8192);
    ssize_t n = read(fd[0], buf, 8191);
    close(fd[0]);
    buf[n < 0 ? 0 : n] = '\0';
    waitpid(pid, NULL, 0);
    strip_ansi(buf);
    return buf;
}

static void run_test(TestCase *t)
{
    char *got = run_shell_ast(t->script);
    if (strcmp(got, t->expected) != 0)
    {
        fprintf(stderr, "FAIL: %s\n  Script: %s\n  Expected:\n%s\n  Got:\n%s\n",
                t->name, t->script, t->expected, got);
        g_fail++;
    }
    else
    {
        printf("PASS: %s\n", t->name);
        g_pass++;
    }
    free(got);
}

int main(void)
{
    for (int i = 0; tests[i].name != NULL; i++)
        run_test(&tests[i]);

    unlink("test.sh");

    printf("\nResults: %d passed, %d failed\n", g_pass, g_fail);
    return g_fail > 0 ? 1 : 0;
}
