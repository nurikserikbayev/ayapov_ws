// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/MotorCmds.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__MOTOR_CMDS__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__MOTOR_CMDS__TRAITS_HPP_

#include "go2_interfaces/msg/detail/motor_cmds__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::MotorCmds>()
{
  return "go2_interfaces::msg::MotorCmds";
}

template<>
inline const char * name<go2_interfaces::msg::MotorCmds>()
{
  return "go2_interfaces/msg/MotorCmds";
}

template<>
struct has_fixed_size<go2_interfaces::msg::MotorCmds>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<go2_interfaces::msg::MotorCmds>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<go2_interfaces::msg::MotorCmds>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__MOTOR_CMDS__TRAITS_HPP_
