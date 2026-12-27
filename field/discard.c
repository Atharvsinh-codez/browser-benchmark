#define _GNU_SOURCE
#include <errno.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <unistd.h>

int madvise(void *addr, size_t length, int advice) {
    int rc = syscall(SYS_madvise, addr, length, advice);
    if (rc == -1 && errno == EINVAL && advice == MADV_FREE)
        return syscall(SYS_madvise, addr, length, MADV_DONTNEED);
    return rc;
}
