
// clang-format off

\#include "${search_relpath($os.path.join($outdir, $out_file + '.h'))}"

#if $macro_judgement
$macro_judgement
#end if
\#include "cocos/bindings/manual/jsb_conversions.h"
\#include "cocos/bindings/manual/jsb_global.h"
#for header in $headers
    #set include_header = os.path.basename(header)
    #if include_header in $replace_headers
\#include "${replace_headers[include_header]}"
    #else
\#include "${search_relpath($include_header)}"
    #end if
#end for
#if $cpp_headers
#for header in $cpp_headers
\#include "${header}"
#end for
#end if

#ifndef JSB_ALLOC
#define JSB_ALLOC(kls, ...) new (std::nothrow) kls(__VA_ARGS__)
#endif

#ifndef JSB_FREE
#define JSB_FREE(ptr) delete ptr
#endif

\#if CC_DEBUG
static bool js_${prefix}_getter_return_true(se::State& s) // NOLINT(readability-identifier-naming)
{
    s.rval().setBoolean(true);
    return true;
}
SE_BIND_PROP_GET(js_${prefix}_getter_return_true)
\#endif
