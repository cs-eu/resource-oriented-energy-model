
#ifndef TRACE_MACRO_DEFINITIONS_H
#define TRACE_MACRO_DEFINITIONS_H

#include <stdio.h>

#include "freertos/task.h"

extern char* xTaskThatWasRunning;

#undef traceTASK_SWITCHED_IN
void TraceTaskSwitchIn(char*);
#define traceTASK_SWITCHED_IN() TraceTaskSwitchIn(pxCurrentTCB[xPortGetCoreID()]->pcTaskName)

    
#endif /* TRACE_MACRO_DEFINITIONS_H */
