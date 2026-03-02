// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/LowState.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__LOW_STATE__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__LOW_STATE__TRAITS_HPP_

#include "go2_interfaces/msg/detail/low_state__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

// Include directives for member types
// Member 'imu_state'
#include "go2_interfaces/msg/detail/imu__traits.hpp"
// Member 'motor_state'
#include "go2_interfaces/msg/detail/motor_state__traits.hpp"
// Member 'bms_state'
#include "go2_interfaces/msg/detail/bms_state__traits.hpp"

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::LowState>()
{
  return "go2_interfaces::msg::LowState";
}

template<>
inline const char * name<go2_interfaces::msg::LowState>()
{
  return "go2_interfaces/msg/LowState";
}

template<>
struct has_fixed_size<go2_interfaces::msg::LowState>
  : std::integral_constant<bool, has_fixed_size<go2_interfaces::msg::BmsState>::value && has_fixed_size<go2_interfaces::msg::IMU>::value && has_fixed_size<go2_interfaces::msg::MotorState>::value> {};

template<>
struct has_bounded_size<go2_interfaces::msg::LowState>
  : std::integral_constant<bool, has_bounded_size<go2_interfaces::msg::BmsState>::value && has_bounded_size<go2_interfaces::msg::IMU>::value && has_bounded_size<go2_interfaces::msg::MotorState>::value> {};

template<>
struct is_message<go2_interfaces::msg::LowState>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__LOW_STATE__TRAITS_HPP_
