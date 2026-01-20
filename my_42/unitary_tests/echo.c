#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "src/builtin/builtin.h"

int builtin_echo(char **args);

static int g_pass = 0;
static int g_fail = 0;

static char *capture(char **args)
{
    int fd[2];
    assert(pipe(fd) != -1);
    int save = dup(STDOUT_FILENO);
    dup2(fd[1], STDOUT_FILENO);
    close(fd[1]);
    builtin_echo(args);
    fflush(stdout);
    dup2(save, STDOUT_FILENO);
    close(save);
    char *buf = malloc(4096);
    ssize_t n = read(fd[0], buf, 4095);
    close(fd[0]);
    buf[n < 0 ? 0 : n] = '\0';
    return buf;
}

#define TEST(name, expected, ...)                                              \
    do                                                                         \
    {                                                                          \
        char *a[] = { __VA_ARGS__, NULL };                                     \
        char *o = capture(a);                                                  \
        if (strcmp(o, expected))                                               \
        {                                                                      \
            fprintf(stderr, "FAIL: %s\n  Exp: \"%s\"\n  Got: \"%s\"\n", name,  \
                    expected, o);                                              \
            g_fail++;                                                          \
        }                                                                      \
        else                                                                   \
        {                                                                      \
            printf("PASS: %s\n", name);                                        \
            g_pass++;                                                          \
        }                                                                      \
        free(o);                                                               \
    } while (0)

int main(void)
{
    // Basic
    TEST("simple", "hello\n", "echo", "hello");
    TEST("multi args", "a b c\n", "echo", "a", "b", "c");
    TEST("no args", "\n", "echo");

    // Flag -n
    TEST("-n", "hello", "echo", "-n", "hello");
    TEST("-n no args", "", "echo", "-n");

    // Flag -e
    TEST("-e \\n", "hello\nworld\n", "echo", "-e", "hello\\nworld");
    TEST("-e \\t", "hello\tworld\n", "echo", "-e", "hello\\tworld");
    TEST("-e \\\\", "hello\\world\n", "echo", "-e", "hello\\\\world");

    // Flag -E
    TEST("-E literal", "hellonworld\n", "echo", "-E", "hello\\nworld");

    // Combined
    TEST("-ne", "hello\nworld", "echo", "-ne", "hello\\nworld");
    TEST("-Ee (e wins)", "hello\nworld\n", "echo", "-Ee", "hello\\nworld");

    // Invalid flags
    TEST("-x as arg", "-x hello\n", "echo", "-x", "hello");

    printf("\nResults: %d passed, %d failed\n", g_pass, g_fail);
    return g_fail > 0 ? 1 : 0;
}
