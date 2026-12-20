#include "fir.h"
#include "coefficients.h"
#include <string.h>
#ifndef FIR_USE_CUSTOM
#define FIR_USE_CUSTOM 0
#endif
#if FIR_USE_CUSTOM && defined(FIR_TTA)
#include <tceops.h>
#endif
static inline int32_t accumulate(int32_t a,int32_t b,int32_t sum)
{
#if FIR_USE_CUSTOM
#ifdef FIR_TTA
    int result;
    _TCE_FIRMAC(a,b,sum,result);
    return result;
#else
    uint32_t bits=(uint32_t)a*(uint32_t)b+(uint32_t)sum;
    int32_t result;
    memcpy(&result,&bits,sizeof(result));
    return result;
#endif
#else
    /* The coefficient/input range proves every product and partial sum fits. */
    return a*b+sum;
#endif
}
void fir_reset(fir_state *state)
{
    memset(state,0,sizeof(*state));
}
int32_t fir_quantize(int32_t sum)
{
    int32_t magnitude=sum<0?-sum:sum;
    int32_t whole=magnitude>>15,remaining=magnitude&32767;
    if(remaining>16384 || (remaining==16384 && (whole&1)))++whole;
    if(sum<0)whole=-whole;
    if(whole>127)whole=127;
    if(whole<-128)whole=-128;
    return whole+128;
}
int32_t fir_push(fir_state *state,int32_t unsigned_sample)
{
    uint32_t i,head=state->next;
    int32_t sum=0;
    state->history[head]=unsigned_sample-128;
    for(i=0;i<16;++i)
        sum=accumulate(fir_coefficients[i],state->history[(head-i)&15u],sum);
    state->next=(head+1)&15u;
    return fir_quantize(sum);
}
