#ifndef __TRACE_RESOURCE_H__
#define __TRACE_RESOURCE_H__

#include <esp_err.h>
#include "tracemessage.pb-c.h"

#define MAX_MSG_SIZE 100

#ifdef __cplusplus
extern "C" {
#endif

esp_err_t trace_resource(Resource resource, State state, char *substate);
char *get_cpu_freq();

#ifdef __cplusplus
}
#endif

#endif 