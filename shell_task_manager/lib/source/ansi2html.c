#include "ansi2html.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>

#define MAX_STYLE_LEN 65536

static void escape_html_char(char c, char* out) {
    out[0] = '\0';
    switch (c) {
        case '&': strcat(out, "&amp;"); break;
        case '<': strcat(out, "&lt;"); break;
        case '>': strcat(out, "&gt;"); break;
        case ' ': strcat(out, "&nbsp;"); break;
        case '\r': strcat(out, ""); break;
        case '\n': strcat(out, "<br>"); break;
        default: {
            size_t len = strlen(out);
            out[len] = c;
            out[len + 1] = '\0';
        }
    }
}

static void append_style(char* style_buf, const char* style) {
    if (strlen(style_buf) + strlen(style) + 2 < MAX_STYLE_LEN) {
        strcat(style_buf, style);
        strcat(style_buf, ";");
    }
}

static void apply_style(int* codes, int count, char* style_buf) {
    style_buf[0] = '\0';
    for (int i = 0; i < count; ++i) {
        int code = codes[i];
        switch (code) {
            case 0: style_buf[0] = '\0'; break;
            case 1: append_style(style_buf, "font-weight:bold"); break;
            case 3: append_style(style_buf, "font-style:italic"); break;
            case 4: append_style(style_buf, "text-decoration:underline"); break;
            case 9: append_style(style_buf, "text-decoration:line-through"); break;
            case 30: append_style(style_buf, "color:#383A42"); break;
            case 31: append_style(style_buf, "color:#E45649"); break;
            case 32: append_style(style_buf, "color:#50A14F"); break;
            case 33: append_style(style_buf, "color:#C18401"); break;
            case 34: append_style(style_buf, "color:#0184BC"); break;
            case 35: append_style(style_buf, "color:#A626A4"); break;
            case 36: append_style(style_buf, "color:#0997B3"); break;
            case 37: append_style(style_buf, "color:#FAFAFA"); break;
            case 90: append_style(style_buf, "color:#A0A1A7"); break;
            case 91: append_style(style_buf, "color:#E06C75"); break;
            case 92: append_style(style_buf, "color:#98C379"); break;
            case 93: append_style(style_buf, "color:#E5C07B"); break;
            case 94: append_style(style_buf, "color:#61AFEF"); break;
            case 95: append_style(style_buf, "color:#C678DD"); break;
            case 96: append_style(style_buf, "color:#56B6C2"); break;
            case 97: append_style(style_buf, "color:#FFFFFF"); break;
            case 40: append_style(style_buf, "background-color:#383A42"); break;
            case 41: append_style(style_buf, "background-color:#E45649"); break;
            case 42: append_style(style_buf, "background-color:#50A14F"); break;
            case 43: append_style(style_buf, "background-color:#C18401"); break;
            case 44: append_style(style_buf, "background-color:#0184BC"); break;
            case 45: append_style(style_buf, "background-color:#A626A4"); break;
            case 46: append_style(style_buf, "background-color:#0997B3"); break;
            case 47: append_style(style_buf, "background-color:#FAFAFA"); break;
            case 49: append_style(style_buf, "background-color:transparent"); break;
            default:
                if (code == 38 && i + 2 < count && codes[i+1] == 5) {
                    int idx = codes[i+2];
                    char color[32];
                    if (idx < 16) {
                        const char* colors[] = {
                            "#000000", "#800000", "#008000", "#808000",
                            "#000080", "#800080", "#008080", "#c0c0c0",
                            "#808080", "#ff0000", "#00ff00", "#ffff00",
                            "#0000ff", "#ff00ff", "#00ffff", "#ffffff"
                        };
                        snprintf(color, sizeof(color), "color:%s", colors[idx]);
                    } else if (idx >= 16 && idx <= 231) {
                        idx -= 16;
                        int r = (idx / 36) % 6;
                        int g = (idx / 6) % 6;
                        int b = idx % 6;
                        snprintf(color, sizeof(color), "color:rgb(%d,%d,%d)", r*51, g*51, b*51);
                    } else if (idx >= 232 && idx <= 255) {
                        int gray = (idx - 232) * 10 + 8;
                        snprintf(color, sizeof(color), "color:rgb(%d,%d,%d)", gray, gray, gray);
                    }
                    append_style(style_buf, color);
                    i += 2;
                } else if (code == 48 && i + 2 < count && codes[i+1] == 5) {
                    int idx = codes[i+2];
                    char color[32];
                    if (idx < 16) {
                        const char* colors[] = {
                            "#000000", "#800000", "#008000", "#808000",
                            "#000080", "#800080", "#008080", "#c0c0c0",
                            "#808080", "#ff0000", "#00ff00", "#ffff00",
                            "#0000ff", "#ff00ff", "#00ffff", "#ffffff"
                        };
                        snprintf(color, sizeof(color), "background-color:%s", colors[idx]);
                    } else if (idx >= 16 && idx <= 231) {
                        idx -= 16;
                        int r = (idx / 36) % 6;
                        int g = (idx / 6) % 6;
                        int b = idx % 6;
                        snprintf(color, sizeof(color), "background-color:rgb(%d,%d,%d)", r*51, g*51, b*51);
                    } else if (idx >= 232 && idx <= 255) {
                        int gray = (idx - 232) * 10 + 8;
                        snprintf(color, sizeof(color), "background-color:rgb(%d,%d,%d)", gray, gray, gray);
                    }
                    append_style(style_buf, color);
                    i += 2;
                } else if (code == 38 && i + 4 < count && codes[i+1] == 2) {
                    int r = codes[i+2], g = codes[i+3], b = codes[i+4];
                    char color[64];
                    snprintf(color, sizeof(color), "color:rgb(%d,%d,%d)", r, g, b);
                    append_style(style_buf, color);
                    i += 4;
                } else if (code == 48 && i + 4 < count && codes[i+1] == 2) {
                    int r = codes[i+2], g = codes[i+3], b = codes[i+4];
                    char color[64];
                    snprintf(color, sizeof(color), "background-color:rgb(%d,%d,%d)", r, g, b);
                    append_style(style_buf, color);
                    i += 4;
                }
                break;
        }
    }
}

void ansi_to_html(const char* input, char* output, size_t max_len) {
    output[0] = '\0';
    const char* p = input;
    char style[MAX_STYLE_LEN] = "";
    int in_span = 0;

    while (*p && strlen(output) < max_len - 16) {
        if (strncmp(p, "\x1b]8;", 4) == 0) {
            p += 4;
            while (*p && *p != ';') p++;
            if (*p == ';') p++;
            const char* url_start = p;
            while (*p && !(p[0] == '\x1b' && p[1] == '\\')) p++;
            size_t url_len = p - url_start;
            char url[1024] = "";
            strncpy(url, url_start, url_len);
            url[url_len] = '\0';
            if (p[0] == '\x1b' && p[1] == '\\') p += 2;

            strcat(output, "<a href=\"");
            strcat(output, url);
            strcat(output, "\" target=\"_blank\">");

            char link_style[MAX_STYLE_LEN] = "";
            int link_in_span = 0;

            while (*p && strncmp(p, "\x1b]8;;\x1b\\", 7) != 0) {
                if (*p == '\x1b' && *(p + 1) == '[') {
                    p += 2;
                    int codes[32] = {0}, count = 0;
                    while (isdigit(*p)) {
                        codes[count++] = atoi(p);
                        while (isdigit(*p)) p++;
                        if (*p == ';') p++;
                        else break;
                    }
                    if (*p == 'm') p++;
                    if (link_in_span) {
                        strcat(output, "</span>");
                        link_in_span = 0;
                    }
                    apply_style(codes, count, link_style);
                    if (strlen(link_style) > 0) {
                        strcat(output, "<span style=\"");
                        strcat(output, link_style);
                        strcat(output, "\">");
                        link_in_span = 1;
                    }
                } else {
                    char temp[32] = "";
                    escape_html_char(*p, temp);
                    strcat(output, temp);
                    p++;
                }
            }

            if (link_in_span) strcat(output, "</span>");
            strcat(output, "</a>");
            if (strncmp(p, "\x1b]8;;\x1b\\", 7) == 0) p += 7;
        }
        else if (*p == '\x1b' && *(p + 1) == '[') {
            p += 2;
            int codes[32] = {0}, count = 0;
            while (isdigit(*p)) {
                codes[count++] = atoi(p);
                while (isdigit(*p)) p++;
                if (*p == ';') p++;
                else break;
            }
            if (*p == 'm') p++;
            if (in_span) {
                strcat(output, "</span>");
                in_span = 0;
            }
            apply_style(codes, count, style);
            if (strlen(style) > 0) {
                strcat(output, "<span style=\"");
                strcat(output, style);
                strcat(output, "\">");
                in_span = 1;
            }
        } else {
            char temp[32] = "";
            escape_html_char(*p, temp);
            strcat(output, temp);
            p++;
        }
    }

    if (in_span) strcat(output, "</span>");
}

//gcc -shared -fPIC -o libansi_to_html.so ansi_to_html.c
