#ifndef ASSP_FIR_H
#define ASSP_FIR_H
#include <stdint.h>
typedef struct {int32_t history[16];uint32_t next;} fir_state;
/* The caller supplies a valid state and raw sample in [0,255]. */
void fir_reset(fir_state *state);
int32_t fir_push(fir_state *state,int32_t unsigned_sample);
/* Precondition: |sum| <= FIR_ACCUMULATOR_BOUND. Returns an unsigned byte carrier. */
int32_t fir_quantize(int32_t sum);
#endif
