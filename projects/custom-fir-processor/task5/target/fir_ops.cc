#include "OSAL.hh"
#include "OperationGlobals.hh"

OPERATION(FIRMAC)
TRIGGER
    // Unsigned arithmetic defines modulo-2^32 behaviour even outside FIR range.
    const UIntWord a = UINT(1), b = UINT(2), c = UINT(3);
    IO(4) = a*b+c;
END_TRIGGER;
END_OPERATION(FIRMAC)
