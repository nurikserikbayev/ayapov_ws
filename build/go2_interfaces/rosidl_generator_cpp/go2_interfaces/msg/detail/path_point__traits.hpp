// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/PathPoint.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__PATH_POINT__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__PATH_POINT__TRAITS_HPP_

#include "go2_interfaces/msg/detail/path_point__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::PathPoint>()
{
  return "go2_interfaces::msg::PathPoint";
}

template<>
inline const char * name<go2_interfaces::msg::PathPoint>()
{
  return "go2_interfaces/msg/PathPoint";
}

template<>
struct has_fixed_size<go2_interfaces::msg::PathPoint>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<go2_interfaces::msg::PathPoint>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<go2_interfaces::msg::PathPoint>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__PATH_POINT__TRAITS_HPP_
