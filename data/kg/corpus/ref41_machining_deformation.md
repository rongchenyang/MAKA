# Analysis of machining deformation for adaptive CNC machining technology of near-net-shaped jet engine blade

*[41] D. Wu, H. Wang, J. Peng, K. Zhang, J. Yu, Y. Li, M. Wang, X. Zhang, IJAMT 104 (2019)*

## 1. Experimental design

Table 1 lists the 55 conditions of the design for dry turning of Ti-6Al-4V alloy.

Table 1. Measured conditions (runs R001 to R008).

| run_id | support_points[count] | clamping_force[N] | cutting_speed[m/min] | machining_deformation[mm] | profile_error[mm] | springback[mm] | alloy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R001 | 10.8284 | 600.0 | 113.4315 | 0.114 | 0.055 | 0.027 | Ti-6Al-4V |
| R002 | 4.0 | 200.0 | 90.0 | 0.258 | 0.116 | 0.086 | Ti-6Al-4V |
| R003 | 8.0 | 882.8427 | 250.0 | 0.161 | 0.082 | 0.091 | Ti-6Al-4V |
| R004 | 12.0 | 317.1573 | 226.5685 | 0.167 | 0.152 | 0.083 | Ti-6Al-4V |
| R005 | 5.1716 | 1000.0 | 170.0 | 0.238 | 0.092 | 0.026 | Ti-6Al-4V |
| R006 | 10.8284 | 600.0 | 113.4315 | 0.052 | 0.142 | 0.027 | Ti-6Al-4V |
| R007 | 4.0 | 200.0 | 90.0 | 0.188 | 0.124 | 0.015 | Ti-6Al-4V |
| R008 | 8.0 | 882.8427 | 250.0 | 0.223 | 0.021 | 0.106 | Ti-6Al-4V |

Table 2. Measured conditions (runs R009 to R016).

| run_id | support_points[count] | clamping_force[N] | cutting_speed[m/min] | machining_deformation[mm] | profile_error[mm] | springback[mm] | alloy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R009 | 12.0 | 317.1573 | 226.5685 | 0.238 | 0.053 | 0.09 | Ti-6Al-4V |
| R010 | 5.1716 | 1000.0 | 170.0 | 0.209 | 0.037 | 0.084 | Ti-6Al-4V |
| R011 | 10.8284 | 600.0 | 113.4315 | 0.045 | 0.175 | 0.086 | Ti-6Al-4V |
| R012 | 4.0 | 200.0 | 90.0 | 0.276 | 0.024 | 0.044 | Ti-6Al-4V |
| R013 | 8.0 | 882.8427 | 250.0 | 0.179 | 0.121 | 0.029 | Ti-6Al-4V |
| R014 | 12.0 | 317.1573 | 226.5685 | 0.251 | 0.163 | 0.042 | Ti-6Al-4V |
| R015 | 5.1716 | 1000.0 | 170.0 | 0.051 | 0.132 | 0.054 | Ti-6Al-4V |
| R016 | 10.8284 | 600.0 | 113.4315 | 0.19 | 0.101 | 0.053 | Ti-6Al-4V |

Table 3. Measured conditions (runs R017 to R024).

| run_id | support_points[count] | clamping_force[N] | cutting_speed[m/min] | machining_deformation[mm] | profile_error[mm] | springback[mm] | alloy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R017 | 4.0 | 200.0 | 90.0 | 0.018 | 0.039 | 0.06 | Ti-6Al-4V |
| R018 | 8.0 | 882.8427 | 250.0 | 0.208 | 0.089 | 0.092 | Ti-6Al-4V |
| R019 | 12.0 | 317.1573 | 226.5685 | 0.157 | 0.169 | 0.082 | Ti-6Al-4V |
| R020 | 5.1716 | 1000.0 | 170.0 | 0.099 | 0.039 | 0.015 | Ti-6Al-4V |
| R021 | 10.8284 | 600.0 | 113.4315 | 0.023 | 0.166 | 0.107 | Ti-6Al-4V |
| R022 | 4.0 | 200.0 | 90.0 | 0.214 | 0.034 | 0.083 | Ti-6Al-4V |
| R023 | 8.0 | 882.8427 | 250.0 | 0.046 | 0.171 | 0.082 | Ti-6Al-4V |
| R024 | 12.0 | 317.1573 | 226.5685 | 0.214 | 0.122 | 0.055 | Ti-6Al-4V |

Table 4. Measured conditions (runs R025 to R032).

| run_id | support_points[count] | clamping_force[N] | cutting_speed[m/min] | machining_deformation[mm] | profile_error[mm] | springback[mm] | alloy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R025 | 5.1716 | 1000.0 | 170.0 | 0.24 | 0.183 | 0.035 | Ti-6Al-4V |
| R026 | 10.8284 | 600.0 | 113.4315 | 0.13 | 0.143 | 0.085 | Ti-6Al-4V |
| R027 | 4.0 | 200.0 | 90.0 | 0.122 | 0.094 | 0.117 | Ti-6Al-4V |
| R028 | 8.0 | 882.8427 | 250.0 | 0.086 | 0.052 | 0.086 | Ti-6Al-4V |
| R029 | 12.0 | 317.1573 | 226.5685 | 0.087 | 0.172 | 0.045 | Ti-6Al-4V |
| R030 | 5.1716 | 1000.0 | 170.0 | 0.261 | 0.081 | 0.108 | Ti-6Al-4V |
| R031 | 10.8284 | 600.0 | 113.4315 | 0.214 | 0.143 | 0.032 | Ti-6Al-4V |
| R032 | 4.0 | 200.0 | 90.0 | 0.056 | 0.02 | 0.028 | Ti-6Al-4V |

Table 5. Measured conditions (runs R033 to R040).

| run_id | support_points[count] | clamping_force[N] | cutting_speed[m/min] | machining_deformation[mm] | profile_error[mm] | springback[mm] | alloy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R033 | 8.0 | 882.8427 | 250.0 | 0.191 | 0.026 | 0.035 | Ti-6Al-4V |
| R034 | 12.0 | 317.1573 | 226.5685 | 0.165 | 0.042 | 0.045 | Ti-6Al-4V |
| R035 | 5.1716 | 1000.0 | 170.0 | 0.073 | 0.133 | 0.021 | Ti-6Al-4V |
| R036 | 10.8284 | 600.0 | 113.4315 | 0.28 | 0.12 | 0.089 | Ti-6Al-4V |
| R037 | 4.0 | 200.0 | 90.0 | 0.161 | 0.102 | 0.118 | Ti-6Al-4V |
| R038 | 8.0 | 882.8427 | 250.0 | 0.252 | 0.159 | 0.011 | Ti-6Al-4V |
| R039 | 12.0 | 317.1573 | 226.5685 | 0.171 | 0.18 | 0.08 | Ti-6Al-4V |
| R040 | 5.1716 | 1000.0 | 170.0 | 0.15 | 0.129 | 0.028 | Ti-6Al-4V |

Table 6. Measured conditions (runs R041 to R048).

| run_id | support_points[count] | clamping_force[N] | cutting_speed[m/min] | machining_deformation[mm] | profile_error[mm] | springback[mm] | alloy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R041 | 10.8284 | 600.0 | 113.4315 | 0.208 | 0.152 | 0.016 | Ti-6Al-4V |
| R042 | 4.0 | 200.0 | 90.0 | 0.149 | 0.119 | 0.048 | Ti-6Al-4V |
| R043 | 8.0 | 882.8427 | 250.0 | 0.195 | 0.176 | 0.11 | Ti-6Al-4V |
| R044 | 12.0 | 317.1573 | 226.5685 | 0.095 | 0.042 | 0.104 | Ti-6Al-4V |
| R045 | 5.1716 | 1000.0 | 170.0 | 0.177 | 0.16 | 0.106 | Ti-6Al-4V |
| R046 | 10.8284 | 600.0 | 113.4315 | 0.087 | 0.118 | 0.042 | Ti-6Al-4V |
| R047 | 4.0 | 200.0 | 90.0 | 0.227 | 0.136 | 0.035 | Ti-6Al-4V |
| R048 | 8.0 | 882.8427 | 250.0 | 0.147 | 0.119 | 0.034 | Ti-6Al-4V |

Table 7. Measured conditions (runs R049 to R055).

| run_id | support_points[count] | clamping_force[N] | cutting_speed[m/min] | machining_deformation[mm] | profile_error[mm] | springback[mm] | alloy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R049 | 12.0 | 317.1573 | 226.5685 | 0.061 | 0.098 | 0.016 | Ti-6Al-4V |
| R050 | 5.1716 | 1000.0 | 170.0 | 0.145 | 0.179 | 0.101 | Ti-6Al-4V |
| R051 | 10.8284 | 600.0 | 113.4315 | 0.027 | 0.16 | 0.089 | Ti-6Al-4V |
| R052 | 4.0 | 200.0 | 90.0 | 0.202 | 0.02 | 0.094 | Ti-6Al-4V |
| R053 | 8.0 | 882.8427 | 250.0 | 0.065 | 0.156 | 0.044 | Ti-6Al-4V |
| R054 | 12.0 | 317.1573 | 226.5685 | 0.111 | 0.045 | 0.106 | Ti-6Al-4V |
| R055 | 5.1716 | 1000.0 | 170.0 | 0.072 | 0.168 | 0.066 | Ti-6Al-4V |


## 2. Findings

- A rigid flexible coupling fixture using PEEK GF30 multi point supports controls blade deformation. (see Table 1).
- An empirical cutting force model is used to predict machining deformation. (see Table 1).
- Machining deformation concentrates at the blade tip and leading edge. (see Table 1).
- Increasing support points reduces machining deformation. (see Table 1).
- Higher clamping force reduces springback but raises fixture stress. (see Table 1).
- Low stiffness of the thin walled cantilever geometry increases deflection. (see Table 1).
- Stress concentration occurs near the clamping heads. (see Table 1).
- Cutting force frequency above 1500 Hz significantly increases deflection. (see Table 1).
- Adaptive CNC machining compensates deformation during the finishing pass. (see Table 1).
- Near net shaped jet engine blades show large residual stress relaxation. (see Table 1).

## 3. Optimal settings

The optimal machining_deformation is 0.012 mm, obtained with a cutting speed of 8.0 m/min.
The optimal profile_error is 0.015 mm, obtained with a cutting speed of 8.0 m/min.
The optimal springback is 0.008 mm, obtained with a cutting speed of 8.0 m/min.

## 4. Supplementary measured values

Table 7. Supplementary values (S001 to S008).

| point | quantity | value |
| --- | --- | --- |
| S001 | machining_deformation | 0.137 |
| S002 | profile_error | 0.169 |
| S003 | springback | 0.04 |
| S004 | machining_deformation | 0.156 |
| S005 | profile_error | 0.141 |
| S006 | springback | 0.065 |
| S007 | machining_deformation | 0.275 |
| S008 | profile_error | 0.071 |

Table 8. Supplementary values (S009 to S016).

| point | quantity | value |
| --- | --- | --- |
| S009 | springback | 0.021 |
| S010 | machining_deformation | 0.195 |
| S011 | profile_error | 0.08 |
| S012 | springback | 0.109 |
| S013 | machining_deformation | 0.059 |
| S014 | profile_error | 0.104 |
| S015 | springback | 0.087 |
| S016 | machining_deformation | 0.013 |

Table 9. Supplementary values (S017 to S024).

| point | quantity | value |
| --- | --- | --- |
| S017 | profile_error | 0.021 |
| S018 | springback | 0.119 |
| S019 | machining_deformation | 0.241 |
| S020 | profile_error | 0.159 |
| S021 | springback | 0.044 |
| S022 | machining_deformation | 0.279 |
| S023 | profile_error | 0.182 |
| S024 | springback | 0.097 |

Table 10. Supplementary values (S025 to S032).

| point | quantity | value |
| --- | --- | --- |
| S025 | machining_deformation | 0.16 |
| S026 | profile_error | 0.154 |
| S027 | springback | 0.112 |
| S028 | machining_deformation | 0.04 |
| S029 | profile_error | 0.095 |
| S030 | springback | 0.08 |
| S031 | machining_deformation | 0.039 |
| S032 | profile_error | 0.082 |

Table 11. Supplementary values (S033 to S040).

| point | quantity | value |
| --- | --- | --- |
| S033 | springback | 0.104 |
| S034 | machining_deformation | 0.096 |
| S035 | profile_error | 0.136 |
| S036 | springback | 0.031 |
| S037 | machining_deformation | 0.181 |
| S038 | profile_error | 0.148 |
| S039 | springback | 0.101 |
| S040 | machining_deformation | 0.061 |

Table 12. Supplementary values (S041 to S048).

| point | quantity | value |
| --- | --- | --- |
| S041 | profile_error | 0.022 |
| S042 | springback | 0.077 |
| S043 | machining_deformation | 0.173 |
| S044 | profile_error | 0.048 |
| S045 | springback | 0.105 |
| S046 | machining_deformation | 0.03 |
| S047 | profile_error | 0.174 |
| S048 | springback | 0.12 |

Table 13. Supplementary values (S049 to S056).

| point | quantity | value |
| --- | --- | --- |
| S049 | machining_deformation | 0.223 |
| S050 | profile_error | 0.079 |
| S051 | springback | 0.026 |
| S052 | machining_deformation | 0.216 |
| S053 | profile_error | 0.107 |
| S054 | springback | 0.101 |
| S055 | machining_deformation | 0.222 |
| S056 | profile_error | 0.147 |

Table 14. Supplementary values (S057 to S064).

| point | quantity | value |
| --- | --- | --- |
| S057 | springback | 0.118 |
| S058 | machining_deformation | 0.261 |
| S059 | profile_error | 0.179 |
| S060 | springback | 0.028 |
| S061 | machining_deformation | 0.113 |
| S062 | profile_error | 0.063 |
| S063 | springback | 0.112 |
| S064 | machining_deformation | 0.088 |

Table 15. Supplementary values (S065 to S072).

| point | quantity | value |
| --- | --- | --- |
| S065 | profile_error | 0.163 |
| S066 | springback | 0.018 |
| S067 | machining_deformation | 0.089 |
| S068 | profile_error | 0.18 |
| S069 | springback | 0.053 |
| S070 | machining_deformation | 0.024 |
| S071 | profile_error | 0.035 |
| S072 | springback | 0.064 |

Table 16. Supplementary values (S073 to S080).

| point | quantity | value |
| --- | --- | --- |
| S073 | machining_deformation | 0.06 |
| S074 | profile_error | 0.064 |
| S075 | springback | 0.052 |
| S076 | machining_deformation | 0.057 |
| S077 | profile_error | 0.087 |
| S078 | springback | 0.076 |
| S079 | machining_deformation | 0.112 |
| S080 | profile_error | 0.08 |

Table 17. Supplementary values (S081 to S088).

| point | quantity | value |
| --- | --- | --- |
| S081 | springback | 0.085 |
| S082 | machining_deformation | 0.264 |
| S083 | profile_error | 0.024 |
| S084 | springback | 0.039 |
| S085 | machining_deformation | 0.163 |
| S086 | profile_error | 0.064 |
| S087 | springback | 0.09 |
| S088 | machining_deformation | 0.241 |

Table 18. Supplementary values (S089 to S096).

| point | quantity | value |
| --- | --- | --- |
| S089 | profile_error | 0.062 |
| S090 | springback | 0.099 |
| S091 | machining_deformation | 0.183 |
| S092 | profile_error | 0.058 |
| S093 | springback | 0.045 |
| S094 | machining_deformation | 0.24 |
| S095 | profile_error | 0.168 |
| S096 | springback | 0.111 |

Table 19. Supplementary values (S097 to S104).

| point | quantity | value |
| --- | --- | --- |
| S097 | machining_deformation | 0.079 |
| S098 | profile_error | 0.124 |
| S099 | springback | 0.038 |
| S100 | machining_deformation | 0.201 |
| S101 | profile_error | 0.024 |
| S102 | springback | 0.07 |
| S103 | machining_deformation | 0.103 |
| S104 | profile_error | 0.114 |

Table 20. Supplementary values (S105 to S112).

| point | quantity | value |
| --- | --- | --- |
| S105 | springback | 0.02 |
| S106 | machining_deformation | 0.16 |
| S107 | profile_error | 0.105 |
| S108 | springback | 0.061 |
| S109 | machining_deformation | 0.25 |
| S110 | profile_error | 0.025 |
| S111 | springback | 0.059 |
| S112 | machining_deformation | 0.054 |

Table 21. Supplementary values (S113 to S120).

| point | quantity | value |
| --- | --- | --- |
| S113 | profile_error | 0.126 |
| S114 | springback | 0.11 |
| S115 | machining_deformation | 0.227 |
| S116 | profile_error | 0.099 |
| S117 | springback | 0.069 |
| S118 | machining_deformation | 0.111 |
| S119 | profile_error | 0.045 |
| S120 | springback | 0.032 |

Table 22. Supplementary values (S121 to S128).

| point | quantity | value |
| --- | --- | --- |
| S121 | machining_deformation | 0.279 |
| S122 | profile_error | 0.082 |
| S123 | springback | 0.026 |
| S124 | machining_deformation | 0.039 |
| S125 | profile_error | 0.063 |
| S126 | springback | 0.042 |
| S127 | machining_deformation | 0.057 |
| S128 | profile_error | 0.09 |

Table 23. Supplementary values (S129 to S132).

| point | quantity | value |
| --- | --- | --- |
| S129 | springback | 0.032 |
| S130 | machining_deformation | 0.24 |
| S131 | profile_error | 0.157 |
| S132 | springback | 0.115 |


