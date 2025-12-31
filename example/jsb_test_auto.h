// clang-format off
#pragma once

#include <type_traits>
#include "cocos/bindings/jswrapper/SeApi.h"
#include "cocos/bindings/manual/jsb_conversions.h"
#include "player.h"

bool register_all_test(se::Object *obj);                   // NOLINT

JSB_REGISTER_OBJECT_TYPE(Player);


extern se::Object *__jsb_Player_proto;   // NOLINT
extern se::Class *__jsb_Player_class;    // NOLINT

bool js_register_Player(se::Object *obj); // NOLINT

SE_DECLARE_FUNC(js_test_Player_attack);
SE_DECLARE_FUNC(js_test_Player_debugLog);
SE_DECLARE_FUNC(js_test_Player_getHealth);
SE_DECLARE_FUNC(js_test_Player_getName);
SE_DECLARE_FUNC(js_test_Player_internalUpdate);
SE_DECLARE_FUNC(js_test_Player_setHealth);
SE_DECLARE_FUNC(js_test_Player_setName);
SE_DECLARE_FUNC(js_test_Player_Player);
// clang-format on
