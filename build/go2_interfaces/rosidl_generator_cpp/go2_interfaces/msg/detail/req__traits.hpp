// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/Req.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__REQ__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__REQ__TRAITS_HPP_

#include "go2_interfaces/msg/detail/req__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::Req>()
{
  return "go2_interfaces::msg::Req";
}

template<>
inline const char * name<go2_interfaces::msg::Req>()
{
  return "go2_interfaces/msg/Req";
}

template<>
struct has_fixed_size<go2_interfaces::msg::Req>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<go2_interfaces::msg::Req>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<go2_interfaces::msg::Req>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__REQ__TRAITS_HPP_
