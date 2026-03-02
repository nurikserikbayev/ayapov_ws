// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/LowCmd.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__LOW_CMD__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__LOW_CMD__TRAITS_HPP_

#include "go2_interfaces/msg/detail/low_cmd__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

// Include directives for member types
// Member 'motor_cmd'
#include "go2_interfaces/msg/detail/motor_cmd__traits.hpp"
// Member 'bms_cmd'
#include "go2_interfaces/msg/detail/bms_cmd__traits.hpp"

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::LowCmd>()
{
  return "go2_interfaces::msg::LowCmd";
}

template<>
inline const char * name<go2_interfaces::msg::LowCmd>()
{
  return "go2_interfaces/msg/LowCmd";
}

template<>
struct has_fixed_size<go2_interfaces::msg::LowCmd>
  : std::integral_constant<bool, has_fixed_size<go2_interfaces::msg::BmsCmd>::value && has_fixed_size<go2_interfaces::msg::MotorCmd>::value> {};

template<>
struct has_bounded_size<go2_interfaces::msg::LowCmd>
  : std::integral_constant<bool, has_bounded_size<go2_interfaces::msg::BmsCmd>::value && has_bounded_size<go2_interfaces::msg::MotorCmd>::value> {};

template<>
struct is_message<go2_interfaces::msg::LowCmd>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__LOW_CMD__TRAITS_HPP_
