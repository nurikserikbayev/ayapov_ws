// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from go2_interfaces:msg/VoxelHeightMapState.idl
// generated code does not contain a copyright notice

#ifndef GO2_INTERFACES__MSG__DETAIL__VOXEL_HEIGHT_MAP_STATE__TRAITS_HPP_
#define GO2_INTERFACES__MSG__DETAIL__VOXEL_HEIGHT_MAP_STATE__TRAITS_HPP_

#include "go2_interfaces/msg/detail/voxel_height_map_state__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<go2_interfaces::msg::VoxelHeightMapState>()
{
  return "go2_interfaces::msg::VoxelHeightMapState";
}

template<>
inline const char * name<go2_interfaces::msg::VoxelHeightMapState>()
{
  return "go2_interfaces/msg/VoxelHeightMapState";
}

template<>
struct has_fixed_size<go2_interfaces::msg::VoxelHeightMapState>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<go2_interfaces::msg::VoxelHeightMapState>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<go2_interfaces::msg::VoxelHeightMapState>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // GO2_INTERFACES__MSG__DETAIL__VOXEL_HEIGHT_MAP_STATE__TRAITS_HPP_
