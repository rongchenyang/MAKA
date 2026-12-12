# Optimization of cutting temperature and surface roughness in CNC turning of Ti-6Al-4V alloy using response surface methodology

*[38] S. Hossain, M. Z. Abedin, R. K. Saha, M. Touhiduzzaman, M. J. Hossen, Heliyon 11 (2025)*

## 1. Experimental design

Table 1 lists the 68 conditions of the design for dry turning of Ti-6Al-4V alloy.

Table 1. Measured conditions (runs R001 to R008).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R001 | 80.0 | 0.32 | 1.2243 | 678.579 | 1.405 | Ti-6Al-4V |
| R002 | 160.0 | 0.2 | 0.8 | 714.206 | 0.488 | Ti-6Al-4V |
| R003 | 240.0 | 0.08 | 0.3757 | 703.102 | 1.269 | Ti-6Al-4V |
| R004 | 103.4315 | 0.2849 | 0.2 | 665.375 | 0.75 | Ti-6Al-4V |
| R005 | 216.5685 | 0.1151 | 1.4 | 554.718 | 0.995 | Ti-6Al-4V |
| R006 | 80.0 | 0.32 | 1.2243 | 548.381 | 2.158 | Ti-6Al-4V |
| R007 | 160.0 | 0.2 | 0.8 | 608.681 | 2.756 | Ti-6Al-4V |
| R008 | 240.0 | 0.08 | 0.3757 | 654.793 | 0.885 | Ti-6Al-4V |

Table 2. Measured conditions (runs R009 to R016).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R009 | 103.4315 | 0.2849 | 0.2 | 667.375 | 1.656 | Ti-6Al-4V |
| R010 | 216.5685 | 0.1151 | 1.4 | 469.148 | 1.653 | Ti-6Al-4V |
| R011 | 80.0 | 0.32 | 1.2243 | 414.906 | 1.267 | Ti-6Al-4V |
| R012 | 160.0 | 0.2 | 0.8 | 635.282 | 2.056 | Ti-6Al-4V |
| R013 | 240.0 | 0.08 | 0.3757 | 812.954 | 1.875 | Ti-6Al-4V |
| R014 | 103.4315 | 0.2849 | 0.2 | 420.323 | 1.523 | Ti-6Al-4V |
| R015 | 216.5685 | 0.1151 | 1.4 | 515.084 | 2.211 | Ti-6Al-4V |
| R016 | 80.0 | 0.32 | 1.2243 | 785.325 | 0.54 | Ti-6Al-4V |

Table 3. Measured conditions (runs R017 to R024).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R017 | 160.0 | 0.2 | 0.8 | 734.084 | 1.062 | Ti-6Al-4V |
| R018 | 240.0 | 0.08 | 0.3757 | 486.789 | 1.467 | Ti-6Al-4V |
| R019 | 103.4315 | 0.2849 | 0.2 | 585.878 | 1.047 | Ti-6Al-4V |
| R020 | 216.5685 | 0.1151 | 1.4 | 520.823 | 1.417 | Ti-6Al-4V |
| R021 | 80.0 | 0.32 | 1.2243 | 699.579 | 0.735 | Ti-6Al-4V |
| R022 | 160.0 | 0.2 | 0.8 | 566.587 | 0.925 | Ti-6Al-4V |
| R023 | 240.0 | 0.08 | 0.3757 | 716.006 | 0.948 | Ti-6Al-4V |
| R024 | 103.4315 | 0.2849 | 0.2 | 720.664 | 0.393 | Ti-6Al-4V |

Table 4. Measured conditions (runs R025 to R032).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R025 | 216.5685 | 0.1151 | 1.4 | 769.413 | 1.402 | Ti-6Al-4V |
| R026 | 80.0 | 0.32 | 1.2243 | 802.351 | 2.334 | Ti-6Al-4V |
| R027 | 160.0 | 0.2 | 0.8 | 763.877 | 0.396 | Ti-6Al-4V |
| R028 | 240.0 | 0.08 | 0.3757 | 724.348 | 1.649 | Ti-6Al-4V |
| R029 | 103.4315 | 0.2849 | 0.2 | 782.214 | 1.754 | Ti-6Al-4V |
| R030 | 216.5685 | 0.1151 | 1.4 | 555.858 | 2.608 | Ti-6Al-4V |
| R031 | 80.0 | 0.32 | 1.2243 | 827.793 | 0.879 | Ti-6Al-4V |
| R032 | 160.0 | 0.2 | 0.8 | 471.236 | 1.437 | Ti-6Al-4V |

Table 5. Measured conditions (runs R033 to R040).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R033 | 240.0 | 0.08 | 0.3757 | 686.18 | 0.728 | Ti-6Al-4V |
| R034 | 103.4315 | 0.2849 | 0.2 | 655.996 | 1.694 | Ti-6Al-4V |
| R035 | 216.5685 | 0.1151 | 1.4 | 745.598 | 0.688 | Ti-6Al-4V |
| R036 | 80.0 | 0.32 | 1.2243 | 469.012 | 1.632 | Ti-6Al-4V |
| R037 | 160.0 | 0.2 | 0.8 | 725.958 | 1.805 | Ti-6Al-4V |
| R038 | 240.0 | 0.08 | 0.3757 | 722.09 | 0.987 | Ti-6Al-4V |
| R039 | 103.4315 | 0.2849 | 0.2 | 423.775 | 2.064 | Ti-6Al-4V |
| R040 | 216.5685 | 0.1151 | 1.4 | 681.82 | 0.389 | Ti-6Al-4V |

Table 6. Measured conditions (runs R041 to R048).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R041 | 80.0 | 0.32 | 1.2243 | 446.068 | 2.087 | Ti-6Al-4V |
| R042 | 160.0 | 0.2 | 0.8 | 689.982 | 0.847 | Ti-6Al-4V |
| R043 | 240.0 | 0.08 | 0.3757 | 519.806 | 1.378 | Ti-6Al-4V |
| R044 | 103.4315 | 0.2849 | 0.2 | 418.688 | 1.079 | Ti-6Al-4V |
| R045 | 216.5685 | 0.1151 | 1.4 | 510.756 | 0.426 | Ti-6Al-4V |
| R046 | 80.0 | 0.32 | 1.2243 | 630.356 | 2.701 | Ti-6Al-4V |
| R047 | 160.0 | 0.2 | 0.8 | 442.663 | 2.073 | Ti-6Al-4V |
| R048 | 240.0 | 0.08 | 0.3757 | 667.939 | 1.042 | Ti-6Al-4V |

Table 7. Measured conditions (runs R049 to R056).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R049 | 103.4315 | 0.2849 | 0.2 | 680.261 | 2.276 | Ti-6Al-4V |
| R050 | 216.5685 | 0.1151 | 1.4 | 519.212 | 1.355 | Ti-6Al-4V |
| R051 | 80.0 | 0.32 | 1.2243 | 673.378 | 1.434 | Ti-6Al-4V |
| R052 | 160.0 | 0.2 | 0.8 | 487.98 | 1.34 | Ti-6Al-4V |
| R053 | 240.0 | 0.08 | 0.3757 | 708.505 | 1.802 | Ti-6Al-4V |
| R054 | 103.4315 | 0.2849 | 0.2 | 546.071 | 1.03 | Ti-6Al-4V |
| R055 | 216.5685 | 0.1151 | 1.4 | 481.009 | 2.007 | Ti-6Al-4V |
| R056 | 80.0 | 0.32 | 1.2243 | 737.066 | 0.933 | Ti-6Al-4V |

Table 8. Measured conditions (runs R057 to R064).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R057 | 160.0 | 0.2 | 0.8 | 671.002 | 0.494 | Ti-6Al-4V |
| R058 | 240.0 | 0.08 | 0.3757 | 484.032 | 1.82 | Ti-6Al-4V |
| R059 | 103.4315 | 0.2849 | 0.2 | 564.146 | 1.396 | Ti-6Al-4V |
| R060 | 216.5685 | 0.1151 | 1.4 | 433.139 | 1.6 | Ti-6Al-4V |
| R061 | 80.0 | 0.32 | 1.2243 | 608.852 | 0.9 | Ti-6Al-4V |
| R062 | 160.0 | 0.2 | 0.8 | 673.106 | 0.888 | Ti-6Al-4V |
| R063 | 240.0 | 0.08 | 0.3757 | 558.423 | 0.59 | Ti-6Al-4V |
| R064 | 103.4315 | 0.2849 | 0.2 | 773.785 | 1.732 | Ti-6Al-4V |

Table 9. Measured conditions (runs R065 to R068).

| run_id | cutting_speed[m/min] | feed_rate[mm/rev] | depth_of_cut[mm] | tool_chip_interface_temperature[degC] | surface_roughness_ra[um] | alloy |
| --- | --- | --- | --- | --- | --- | --- |
| R065 | 216.5685 | 0.1151 | 1.4 | 788.749 | 1.188 | Ti-6Al-4V |
| R066 | 80.0 | 0.32 | 1.2243 | 735.914 | 2.01 | Ti-6Al-4V |
| R067 | 160.0 | 0.2 | 0.8 | 429.233 | 2.651 | Ti-6Al-4V |
| R068 | 240.0 | 0.08 | 0.3757 | 622.821 | 1.15 | Ti-6Al-4V |


## 2. Findings

- Response surface methodology is applied to dry CNC turning of Ti-6Al-4V alloy. (see Table 1).
- Cutting speed increases tool chip interface temperature. (see Table 1).
- Feed rate increases surface roughness ra. (see Table 1).
- Depth of cut increases tool chip interface temperature. (see Table 1).
- Cutting speed is the dominant factor for tool chip interface temperature. (see Table 1).
- Feed rate is the dominant factor for surface roughness ra. (see Table 1).
- The optimum is obtained at moderate cutting speed with a low feed rate. (see Table 1).
- Higher feed rate degrades surface finish on titanium alloy. (see Table 1).
- The tool chip interface temperature is measured at the rake face. (see Table 1).
- Surface roughness ra is measured with a contact profilometer. (see Table 1).

## 3. Optimal settings

The optimal tool_chip_interface_temperature is 410.0 degC, obtained with a cutting speed of 160.0 m/min.
The optimal surface_roughness_ra is 0.32 um, obtained with a cutting speed of 160.0 m/min.

## 4. Supplementary measured values

Table 9. Supplementary values (S001 to S008).

| point | quantity | value |
| --- | --- | --- |
| S001 | tool_chip_interface_temperature | 577.973 |
| S002 | surface_roughness_ra | 1.81 |
| S003 | tool_chip_interface_temperature | 571.265 |
| S004 | surface_roughness_ra | 0.687 |
| S005 | tool_chip_interface_temperature | 802.637 |
| S006 | surface_roughness_ra | 2.453 |
| S007 | tool_chip_interface_temperature | 583.904 |
| S008 | surface_roughness_ra | 2.609 |

Table 10. Supplementary values (S009 to S016).

| point | quantity | value |
| --- | --- | --- |
| S009 | tool_chip_interface_temperature | 553.967 |
| S010 | surface_roughness_ra | 0.682 |
| S011 | tool_chip_interface_temperature | 446.374 |
| S012 | surface_roughness_ra | 1.256 |
| S013 | tool_chip_interface_temperature | 445.629 |
| S014 | surface_roughness_ra | 2.603 |
| S015 | tool_chip_interface_temperature | 550.974 |
| S016 | surface_roughness_ra | 1.339 |

Table 11. Supplementary values (S017 to S024).

| point | quantity | value |
| --- | --- | --- |
| S017 | tool_chip_interface_temperature | 758.493 |
| S018 | surface_roughness_ra | 0.372 |
| S019 | tool_chip_interface_temperature | 745.551 |
| S020 | surface_roughness_ra | 2.254 |
| S021 | tool_chip_interface_temperature | 739.729 |
| S022 | surface_roughness_ra | 1.049 |
| S023 | tool_chip_interface_temperature | 485.411 |
| S024 | surface_roughness_ra | 0.637 |

Table 12. Supplementary values (S025 to S032).

| point | quantity | value |
| --- | --- | --- |
| S025 | tool_chip_interface_temperature | 578.193 |
| S026 | surface_roughness_ra | 1.02 |
| S027 | tool_chip_interface_temperature | 798.872 |
| S028 | surface_roughness_ra | 0.429 |
| S029 | tool_chip_interface_temperature | 596.243 |
| S030 | surface_roughness_ra | 1.911 |
| S031 | tool_chip_interface_temperature | 647.907 |
| S032 | surface_roughness_ra | 1.437 |

Table 13. Supplementary values (S033 to S040).

| point | quantity | value |
| --- | --- | --- |
| S033 | tool_chip_interface_temperature | 537.095 |
| S034 | surface_roughness_ra | 1.671 |
| S035 | tool_chip_interface_temperature | 768.768 |
| S036 | surface_roughness_ra | 2.793 |
| S037 | tool_chip_interface_temperature | 827.477 |
| S038 | surface_roughness_ra | 2.563 |
| S039 | tool_chip_interface_temperature | 415.333 |
| S040 | surface_roughness_ra | 1.704 |

Table 14. Supplementary values (S041 to S048).

| point | quantity | value |
| --- | --- | --- |
| S041 | tool_chip_interface_temperature | 615.405 |
| S042 | surface_roughness_ra | 1.829 |
| S043 | tool_chip_interface_temperature | 519.828 |
| S044 | surface_roughness_ra | 2.396 |
| S045 | tool_chip_interface_temperature | 418.165 |
| S046 | surface_roughness_ra | 2.222 |
| S047 | tool_chip_interface_temperature | 821.137 |
| S048 | surface_roughness_ra | 1.68 |

Table 15. Supplementary values (S049 to S056).

| point | quantity | value |
| --- | --- | --- |
| S049 | tool_chip_interface_temperature | 710.293 |
| S050 | surface_roughness_ra | 2.335 |
| S051 | tool_chip_interface_temperature | 557.31 |
| S052 | surface_roughness_ra | 0.418 |
| S053 | tool_chip_interface_temperature | 644.508 |
| S054 | surface_roughness_ra | 1.942 |
| S055 | tool_chip_interface_temperature | 635.74 |
| S056 | surface_roughness_ra | 2.601 |

Table 16. Supplementary values (S057 to S064).

| point | quantity | value |
| --- | --- | --- |
| S057 | tool_chip_interface_temperature | 759.592 |
| S058 | surface_roughness_ra | 2.44 |
| S059 | tool_chip_interface_temperature | 628.086 |
| S060 | surface_roughness_ra | 2.736 |
| S061 | tool_chip_interface_temperature | 515.928 |
| S062 | surface_roughness_ra | 0.608 |
| S063 | tool_chip_interface_temperature | 440.657 |
| S064 | surface_roughness_ra | 2.584 |

Table 17. Supplementary values (S065 to S072).

| point | quantity | value |
| --- | --- | --- |
| S065 | tool_chip_interface_temperature | 599.654 |
| S066 | surface_roughness_ra | 2.762 |
| S067 | tool_chip_interface_temperature | 779.464 |
| S068 | surface_roughness_ra | 2.152 |
| S069 | tool_chip_interface_temperature | 730.13 |
| S070 | surface_roughness_ra | 1.583 |
| S071 | tool_chip_interface_temperature | 508.769 |
| S072 | surface_roughness_ra | 1.065 |

Table 18. Supplementary values (S073 to S080).

| point | quantity | value |
| --- | --- | --- |
| S073 | tool_chip_interface_temperature | 618.918 |
| S074 | surface_roughness_ra | 0.904 |
| S075 | tool_chip_interface_temperature | 757.089 |
| S076 | surface_roughness_ra | 1.327 |
| S077 | tool_chip_interface_temperature | 537.69 |
| S078 | surface_roughness_ra | 2.393 |
| S079 | tool_chip_interface_temperature | 682.714 |
| S080 | surface_roughness_ra | 1.006 |

Table 19. Supplementary values (S081 to S088).

| point | quantity | value |
| --- | --- | --- |
| S081 | tool_chip_interface_temperature | 504.036 |
| S082 | surface_roughness_ra | 0.66 |
| S083 | tool_chip_interface_temperature | 461.702 |
| S084 | surface_roughness_ra | 2.29 |
| S085 | tool_chip_interface_temperature | 757.427 |
| S086 | surface_roughness_ra | 1.703 |
| S087 | tool_chip_interface_temperature | 627.541 |
| S088 | surface_roughness_ra | 1.331 |

Table 20. Supplementary values (S089 to S096).

| point | quantity | value |
| --- | --- | --- |
| S089 | tool_chip_interface_temperature | 613.596 |
| S090 | surface_roughness_ra | 1.122 |
| S091 | tool_chip_interface_temperature | 657.871 |
| S092 | surface_roughness_ra | 2.107 |
| S093 | tool_chip_interface_temperature | 797.0 |
| S094 | surface_roughness_ra | 1.325 |
| S095 | tool_chip_interface_temperature | 453.074 |
| S096 | surface_roughness_ra | 2.343 |

Table 21. Supplementary values (S097 to S104).

| point | quantity | value |
| --- | --- | --- |
| S097 | tool_chip_interface_temperature | 650.395 |
| S098 | surface_roughness_ra | 2.418 |
| S099 | tool_chip_interface_temperature | 743.789 |
| S100 | surface_roughness_ra | 1.041 |
| S101 | tool_chip_interface_temperature | 724.725 |
| S102 | surface_roughness_ra | 2.631 |
| S103 | tool_chip_interface_temperature | 472.75 |
| S104 | surface_roughness_ra | 0.736 |

Table 22. Supplementary values (S105 to S112).

| point | quantity | value |
| --- | --- | --- |
| S105 | tool_chip_interface_temperature | 555.186 |
| S106 | surface_roughness_ra | 2.222 |
| S107 | tool_chip_interface_temperature | 724.211 |
| S108 | surface_roughness_ra | 0.928 |
| S109 | tool_chip_interface_temperature | 464.832 |
| S110 | surface_roughness_ra | 2.583 |
| S111 | tool_chip_interface_temperature | 434.356 |
| S112 | surface_roughness_ra | 0.458 |

Table 23. Supplementary values (S113 to S120).

| point | quantity | value |
| --- | --- | --- |
| S113 | tool_chip_interface_temperature | 637.515 |
| S114 | surface_roughness_ra | 2.121 |
| S115 | tool_chip_interface_temperature | 492.489 |
| S116 | surface_roughness_ra | 2.313 |
| S117 | tool_chip_interface_temperature | 583.562 |
| S118 | surface_roughness_ra | 0.477 |
| S119 | tool_chip_interface_temperature | 555.492 |
| S120 | surface_roughness_ra | 2.742 |

Table 24. Supplementary values (S121 to S128).

| point | quantity | value |
| --- | --- | --- |
| S121 | tool_chip_interface_temperature | 516.856 |
| S122 | surface_roughness_ra | 2.622 |
| S123 | tool_chip_interface_temperature | 481.69 |
| S124 | surface_roughness_ra | 2.63 |
| S125 | tool_chip_interface_temperature | 462.409 |
| S126 | surface_roughness_ra | 1.416 |
| S127 | tool_chip_interface_temperature | 433.938 |
| S128 | surface_roughness_ra | 1.39 |

Table 25. Supplementary values (S129 to S136).

| point | quantity | value |
| --- | --- | --- |
| S129 | tool_chip_interface_temperature | 454.877 |
| S130 | surface_roughness_ra | 2.631 |
| S131 | tool_chip_interface_temperature | 703.009 |
| S132 | surface_roughness_ra | 0.338 |
| S133 | tool_chip_interface_temperature | 462.129 |
| S134 | surface_roughness_ra | 1.822 |
| S135 | tool_chip_interface_temperature | 636.79 |
| S136 | surface_roughness_ra | 0.72 |

Table 26. Supplementary values (S137 to S144).

| point | quantity | value |
| --- | --- | --- |
| S137 | tool_chip_interface_temperature | 634.298 |
| S138 | surface_roughness_ra | 2.358 |
| S139 | tool_chip_interface_temperature | 818.217 |
| S140 | surface_roughness_ra | 1.485 |
| S141 | tool_chip_interface_temperature | 443.4 |
| S142 | surface_roughness_ra | 2.499 |
| S143 | tool_chip_interface_temperature | 590.445 |
| S144 | surface_roughness_ra | 0.733 |

Table 27. Supplementary values (S145 to S152).

| point | quantity | value |
| --- | --- | --- |
| S145 | tool_chip_interface_temperature | 458.439 |
| S146 | surface_roughness_ra | 2.514 |
| S147 | tool_chip_interface_temperature | 809.223 |
| S148 | surface_roughness_ra | 1.351 |
| S149 | tool_chip_interface_temperature | 697.961 |
| S150 | surface_roughness_ra | 0.957 |
| S151 | tool_chip_interface_temperature | 483.543 |
| S152 | surface_roughness_ra | 0.555 |

Table 28. Supplementary values (S153 to S160).

| point | quantity | value |
| --- | --- | --- |
| S153 | tool_chip_interface_temperature | 620.277 |
| S154 | surface_roughness_ra | 2.0 |
| S155 | tool_chip_interface_temperature | 734.397 |
| S156 | surface_roughness_ra | 1.799 |
| S157 | tool_chip_interface_temperature | 439.45 |
| S158 | surface_roughness_ra | 0.856 |
| S159 | tool_chip_interface_temperature | 435.185 |
| S160 | surface_roughness_ra | 2.571 |

Table 29. Supplementary values (S161 to S168).

| point | quantity | value |
| --- | --- | --- |
| S161 | tool_chip_interface_temperature | 629.681 |
| S162 | surface_roughness_ra | 0.442 |
| S163 | tool_chip_interface_temperature | 575.234 |
| S164 | surface_roughness_ra | 2.286 |
| S165 | tool_chip_interface_temperature | 659.16 |
| S166 | surface_roughness_ra | 0.831 |
| S167 | tool_chip_interface_temperature | 710.409 |
| S168 | surface_roughness_ra | 2.376 |

Table 30. Supplementary values (S169 to S176).

| point | quantity | value |
| --- | --- | --- |
| S169 | tool_chip_interface_temperature | 539.014 |
| S170 | surface_roughness_ra | 1.049 |
| S171 | tool_chip_interface_temperature | 639.181 |
| S172 | surface_roughness_ra | 0.556 |
| S173 | tool_chip_interface_temperature | 779.882 |
| S174 | surface_roughness_ra | 2.273 |
| S175 | tool_chip_interface_temperature | 688.517 |
| S176 | surface_roughness_ra | 2.527 |

Table 31. Supplementary values (S177 to S184).

| point | quantity | value |
| --- | --- | --- |
| S177 | tool_chip_interface_temperature | 645.762 |
| S178 | surface_roughness_ra | 2.744 |
| S179 | tool_chip_interface_temperature | 821.573 |
| S180 | surface_roughness_ra | 0.929 |
| S181 | tool_chip_interface_temperature | 504.277 |
| S182 | surface_roughness_ra | 2.752 |
| S183 | tool_chip_interface_temperature | 487.283 |
| S184 | surface_roughness_ra | 2.109 |

Table 32. Supplementary values (S185 to S192).

| point | quantity | value |
| --- | --- | --- |
| S185 | tool_chip_interface_temperature | 654.395 |
| S186 | surface_roughness_ra | 2.266 |
| S187 | tool_chip_interface_temperature | 460.068 |
| S188 | surface_roughness_ra | 1.106 |
| S189 | tool_chip_interface_temperature | 599.413 |
| S190 | surface_roughness_ra | 1.354 |
| S191 | tool_chip_interface_temperature | 642.536 |
| S192 | surface_roughness_ra | 2.181 |

Table 33. Supplementary values (S193 to S200).

| point | quantity | value |
| --- | --- | --- |
| S193 | tool_chip_interface_temperature | 708.148 |
| S194 | surface_roughness_ra | 2.035 |
| S195 | tool_chip_interface_temperature | 818.311 |
| S196 | surface_roughness_ra | 2.828 |
| S197 | tool_chip_interface_temperature | 529.422 |
| S198 | surface_roughness_ra | 0.967 |
| S199 | tool_chip_interface_temperature | 788.952 |
| S200 | surface_roughness_ra | 0.491 |

Table 34. Supplementary values (S201 to S207).

| point | quantity | value |
| --- | --- | --- |
| S201 | tool_chip_interface_temperature | 676.289 |
| S202 | surface_roughness_ra | 0.7 |
| S203 | tool_chip_interface_temperature | 699.948 |
| S204 | surface_roughness_ra | 1.739 |
| S205 | tool_chip_interface_temperature | 718.475 |
| S206 | surface_roughness_ra | 1.951 |
| S207 | tool_chip_interface_temperature | 515.381 |


## 5. Annotation index

- Annotation A001 records tool_chip_interface_temperature for Ti-6Al-4V (see Table 1).

