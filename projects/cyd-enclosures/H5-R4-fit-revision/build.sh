#!/bin/sh
set -eu
cd "$(dirname "$0")"
for v in N C; do
  for p in front rear; do
    openscad -o "CYD_H5${v}4_${p}.stl" -D "variant=\"$v\"" -D "part=\"$p\"" CYD_H5R4.scad
  done
done
for p in usb_front usb_rear; do
 openscad -o "CYD_H5N4_${p}_coupon.stl" -D 'variant="N"' -D "part=\"$p\"" CYD_H5R4.scad
done
