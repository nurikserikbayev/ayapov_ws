// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/TimeSpec.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__TIME_SPEC__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__TIME_SPEC__TRAITS_HPP_

#include "go2_interfaces/msg/detail/time_spec__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::TimeSpec>()
{
  return "go2_interfaces::msg::TimeSpec";
}

template<>
inline const char * name<go2_interfaces::msg::TimeSpec>()
{
  return "go2_interfaces/msg/TimeSpec";
}

template<>
struct has_fixed_size<go2_interfaces::msg::TimeSpec>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<go2_interfaces::msg::TimeSpec>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<go2_interfaces::msg::TimeSpec>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__TIME_SPEC__TRAITS_HPP_
