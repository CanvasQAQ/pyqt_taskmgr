#ifndef ANSI_TO_HTML_H
#define ANSI_TO_HTML_H

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

void ansi_to_html(const char* input, char* output, size_t max_len);

#ifdef __cplusplus
}
#endif

#endif // ANSI_TO_HTML_H
