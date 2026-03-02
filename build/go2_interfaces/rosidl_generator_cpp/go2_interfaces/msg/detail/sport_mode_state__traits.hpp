// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/SportModeState.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__SPORT_MODE_STATE__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__SPORT_MODE_STATE__TRAITS_HPP_

#include "go2_interfaces/msg/detail/sport_mode_state__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

// Include directives for member types
// Member 'stamp'
#include "go2_interfaces/msg/detail/time_spec__traits.hpp"
// Member 'imu_state'
#include "go2_interfaces/msg/detail/imu__traits.hpp"

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::SportModeState>()
{
  return "go2_interfaces::msg::SportModeState";
}

template<>
inline const char * name<go2_interfaces::msg::SportModeState>()
{
  return "go2_interfaces/msg/SportModeState";
}

template<>
struct has_fixed_size<go2_interfaces::msg::SportModeState>
  : std::integral_constant<bool, has_fixed_size<go2_interfaces::msg::IMU>::value && has_fixed_size<go2_interfaces::msg::TimeSpec>::value> {};

template<>
struct has_bounded_size<go2_interfaces::msg::SportModeState>
  : std::integral_constant<bool, has_bounded_size<go2_interfaces::msg::IMU>::value && has_bounded_size<go2_interfaces::msg::TimeSpec>::value> {};

template<>
struct is_message<go2_interfaces::msg::SportModeState>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__SPORT_MODE_STATE__TRAITS_HPP_
