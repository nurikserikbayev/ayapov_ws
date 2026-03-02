// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/SportModeCmd.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__SPORT_MODE_CMD__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__SPORT_MODE_CMD__TRAITS_HPP_

#include "go2_interfaces/msg/detail/sport_mode_cmd__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

// Include directives for member types
// Member 'bms_cmd'
#include "go2_interfaces/msg/detail/bms_cmd__traits.hpp"
// Member 'path_point'
#include "go2_interfaces/msg/detail/path_point__traits.hpp"

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::SportModeCmd>()
{
  return "go2_interfaces::msg::SportModeCmd";
}

template<>
inline const char * name<go2_interfaces::msg::SportModeCmd>()
{
  return "go2_interfaces/msg/SportModeCmd";
}

template<>
struct has_fixed_size<go2_interfaces::msg::SportModeCmd>
  : std::integral_constant<bool, has_fixed_size<go2_interfaces::msg::BmsCmd>::value && has_fixed_size<go2_interfaces::msg::PathPoint>::value> {};

template<>
struct has_bounded_size<go2_interfaces::msg::SportModeCmd>
  : std::integral_constant<bool, has_bounded_size<go2_interfaces::msg::BmsCmd>::value && has_bounded_size<go2_interfaces::msg::PathPoint>::value> {};

template<>
struct is_message<go2_interfaces::msg::SportModeCmd>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__SPORT_MODE_CMD__TRAITS_HPP_
