#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static int g_pass = 0;
static int g_fail = 0;

static int run_shell(const char *shell, const char *arg, const char *script)
{
    FILE *f = fopen("test.sh", "w");
    assert(f != NULL);
    fprintf(f, "%s\n", script);
    fclose(f);

    pid_t pid = fork();
    assert(pid != -1);

    if (pid == 0)
    {
        if (arg)
            execlp(shell, shell, arg, "test.sh", NULL);
        else
            execlp(shell, shell, "test.sh", NULL);
        _exit(127);
    }

    int status;
    waitpid(pid, &status, 0);
    if (WIFEXITED(status))
        return WEXITSTATUS(status);
    return -1;
}

#define TEST(name, script)                                                     \
    do                                                                         \
    {                                                                          \
        int expected = run_shell("bash", "--posix", script);                   \
        int got = run_shell(                                                   \
            getenv("BIN_PATH") ? getenv("BIN_PATH") : "./42sh", NULL, script); \
        if (expected != got)                                                   \
        {                                                                      \
            fprintf(                                                           \
                stderr,                                                        \
                "FAIL: %s\n  Script: %s\n  Expected: %d\n  Got:      %d\n",    \
                name, script, expected, got);                                  \
            g_fail++;                                                          \
        }                                                                      \
        else                                                                   \
        {                                                                      \
            printf("PASS: %s\n", name);                                        \
            g_pass++;                                                          \
        }                                                                      \
    } while (0)

#define TEST_EXPECT(name, script, exp)                                         \
    do                                                                         \
    {                                                                          \
        int got = run_shell(                                                   \
            getenv("BIN_PATH") ? getenv("BIN_PATH") : "./42sh", NULL, script); \
        if (exp != got)                                                        \
        {                                                                      \
            fprintf(                                                           \
                stderr,                                                        \
                "FAIL: %s\n  Script: %s\n  Expected: %d\n  Got:      %d\n",    \
                name, script, exp, got);                                       \
            g_fail++;                                                          \
        }                                                                      \
        else                                                                   \
        {                                                                      \
            printf("PASS: %s\n", name);                                        \
            g_pass++;                                                          \
        }                                                                      \
    } while (0)

int main(void)
{
    // builtin_true
    TEST("true returns 0", "true");
    TEST("true with arg", "true ignored");

    // builtin_false
    TEST("false returns 1", "false");
    TEST("false with arg", "false ignored");

    // true with if/else
    TEST("if true then", "if true; then echo yes; fi");
    TEST("if true else", "if true; then echo yes; else echo no; fi");
    TEST("if ! true", "if ! true; then echo yes; else echo no; fi");

    // false with if/else
    TEST_EXPECT("if false then", "if false; then echo yes; fi", 1);
    TEST("if false else", "if false; then echo yes; else echo no; fi");
    TEST("if ! false", "if ! false; then echo yes; else echo no; fi");

    // Combined with && and ||
    TEST("true && echo", "true && echo yes");
    TEST("false && echo", "false && echo no");
    TEST("true || echo", "true || echo no");
    TEST("false || echo", "false || echo yes");

    // Cleanup
    unlink("test.sh");

    printf("\nResults: %d passed, %d failed\n", g_pass, g_fail);
    return g_fail > 0 ? 1 : 0;
}
