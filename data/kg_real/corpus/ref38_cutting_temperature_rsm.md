# Optimization of cutting temperature and surface roughness in CNC turning of Ti-6Al-4V alloy using response surface methodology

*[38] S. Hossain, M. Z. Abedin, R. K. Saha, M. Touhiduzzaman, M. J. Hossen, Heliyon 11 (2025)*

Heliyon 11 (2025) e41051
Contents lists available at ScienceDirect
Heliyon
journal homepage: www.cell.com/heliyon
D
Research article
Optimization of cutting temperature and surface roughness in CNC
turning of Ti-6Al-4V alloy using response surface meEthodology
Shazzad Hossaina, Mohammad Zoynal Abedinb, Rotan Kumar Sahaa,*,
Md Touhiduzzamana, Md Jakir Hossenc
T
aDepartment of Industrial and Production Engineering, Dhaka University of Engineering & Technology, Gazipur, Bangladesh
bDepartment of Mechanical Engineering, Dhaka University of Engineering & Technology, Gazipur, Bangladesh
cInstitute of Energy Engineering, Dhaka University of Engineering & Technology, Gazipur, Bangladesh
C
A R T I C L E I N F O A B S T R A C T
Keywords: This study investigates the optimization of cutting conditions for machining titanium alloy (Ti-
Response surface methodology 6Al-4V A ) using Response Surface Methodology (RSM), with the goal of minimizing tool-chip
Ti-6Al-4V alloy interface temperature and surface roughness. The research focuses on key cutting parameters
CNC turning
to investigate the most effective combinations for enhancing surface finish and reducing thermal
Cutting temperature
impact during machining. The present study deals with the dry turning of Ti-6Al-4V alloy with
Surface roughness
carbide alloy inserts in a way to utilize the Analysis of Variance (ANOVA) to develop predictive
Rmodels for minimum surface roughness and optimum temperature. The findings reveal that both
cutting speed and depth of cut are critical in determining machining outcomes. Specifically, a low
cutting speed of 88 m/min coupled with a high depth of cut of 0.20 mm was found to elevate the
cutting temperature to approximately 835 ◦C, resulting a surface roughness of 0.59 μm.
Conversely, increasing the cutting speed to 120 m/min while reducing the depth of cut to 0.10
Tmm significantly lowered the temperature to around 607 ◦C, resulting a surface roughness of
0.19 μm; thus, thereby improving surface finish and reducing thermal stress on the tool. Addi-
tionally, a 27 % reduction in cutting temperature and a minimum surface roughness of 0.19 μm
were achieved with optimal settings of 120 m/min cutting speed, 0.08 mm/rev feed rate, and
E 0.10 mm depth of cut. The study demonstrates the effectiveness of RSM in optimizing machining
parameters for optimum temperature and better surface finish in the titanium alloy machining.
R1. Introduction
In cutting operations, turning is considered to be the most common and very useful method for making various shapes such as
conical, groove, round finish shapes, and so on. While traditional lathes were once predominant, modern computer numerical control
(CNC) machines have largely supplanted them due to their precision, efficiency, and versatility [1]. Titanium’s specific weight is
approximately 60 % higher than aluminium and about two-thirds that of steel; however, it offers a superior strength-to-weight ratio,
making it the strongest structural metal available today. Among titanium alloys, Ti-6Al-4V, composed of 90 % titanium, 6 %
aluminium, and 4 % vanadium, is among the most commonly used materials in industries such as automotive, aerospace, biomedical,
robotics, shipbuilding, and chemicals, due to its exceptional mechanical properties and lightweight [2,3]. This alloy is not only
* Corresponding author.
E-mail address: rotansaha@duet.ac.bd(R.K. Saha).
https://doi.org/10.1016/j.heliyon.2024.e41051
Received 25 August 2024; Received in revised form 30 October 2024; Accepted 5 December 2024
Available online 12 December 2024
2405-8440/© 2024 The Authors. Published by Elsevier Ltd. This is an open access article under the CC BY-NC license
(h ttp://creativecommons.org/licenses/by-nc/4.0/ ).
S. Hossain et al. H e l i y o n 11 (2025) e41051
high-strength but also remarkably lightweight, though its machining presents challenges due to its tough mechanical and reactive
chemical properties. Thermal conductivity is minimal for titanium, making it difficult for heat produced by cutting to disperse fast. As a
result, the cutting edge and tool face receive the majority of the heat, which will shorten the tools life time [4,5]. Cutting operations can
be performed under dry [6] (without coolant) or wet conditions, with many researchers exploring optimal solutions for machining
titanium alloys. Despite the hardness of titanium, dry machining offers several benefits, including cleaner parts, environmentally
friendly operation, reduced waste, and lower machining costs [7,8]. However, successful machining requires careful selection of
cutting parameters such as cutting speed (Vc), feed rate (f), and depth of cut (DOC).
This research highlights the crucial impact of cutting speed, feed rate, and depth of cut on the machining process. Utilizing
D
Response Surface Methodology (RSM) alongside Analysis of Variance (ANOVA), the study systematically determines the optimal
parameter settings to reduce temperature and surface roughness during machining. RSM, a well-established statistical tool for opti-
mizing cutting conditions, is employed to improve the machinability of Ti-6Al-4V alloy [9–12]. Elevated temperatures in the cutting
zone can result in higher cutting forces, increased surface roughness, and accelerated tool wear, underscoring the importance of
selecting appropriate machining parameters [13,14]. This research demonstrates the effEectiveness of RSM in providing both re-
searchers and industrial practitioners with a reliable method for optimizing machining processes. The study’s findings underscore the
importance of statistical quality control tools, such as RSM, in optimizing cutting conditions to achieve minimum tool-chip interface
temperature and surface roughness in CNC turning operations [15,16]. It has been observed that RSM is extensively employed to
predict and optimize surface roughness and cutting forces during hard turning operations using PVD-coated inserts. Modern ceramic
T
tool inserts are particularly advantageous for machining hard materials due to their ability to withstand high temperatures up to
1200 ◦C. Among the tool inserts examined, the CNMG120408-SM has proven to be more effective than the CNMG120412-MF4,
particularly when using a Physical Vapor Deposition (PVD) coated carbide insert [17,18]. This insert has demonstrated superior
performance in reducing cutting force, surface roughness, and tool wear when machining titanium alloys. Additionally, it has been
C
shown that as cutting speed and depth of cut increase, there is a corresponding rise in the depths of compressive residual stress layers,
hardening, and plastic deformation [19]. This research also investigates the influence of turning parameters and tool selection on
surface integrity and fatigue behaviour during the machining of titanium alloys. The Taguchi method, a robust statistical tool, has been
applied to optimize three key parameters: cutting speed, feed rate, and depth of cut, using an L25 orthogonal array. This methodology
was implemented on an EMCO Concept Turn 105 CANC lathe, where five distinct settings for each parameter were tested to maximize
material removal rates [20–22]. The results demonstrate that surface roughness is significantly influenced by spindle speed and feed
rate. Specifically, surface roughness tends to increase with higher feed rates and is found to be greater at lower spindle speeds across all
feed rates. Coated carbide tool [23,24] widely used for hard materials operation due to its high strength and various high steel can be
operated almost 250 to 525 HV hardness materials easily can cut by coated carbide insert tool [25]. According to this study, since the
surface of any work piece is in direcRt contact with the atmosphere, the surface’s qualities can be determined by how long it will
function. Also investigating the potential of applications in hard turning, turning operations have been carried out applied coated
carbide [26].
The widely used CNMA 432 coated inserts are known for providing excellent surface finish and achieving a tool life of approxi-
mately 18 mm per cutting cycle [27]. Research conducted by Aneiro et al. explored the performance of TiCN/Al2O3/TiN-coated
T
carbide tools and, to a lesser extent, PCBN tools in the turning of hardened steels. The prediction and control of surface roughness
in CNC lathe operations have been effectively addressed through neural network modelling, which leverages experimental data
collected from CNC lathe operations for training and validation [28,29]. Neural network models provide valuable insights into
optimizing machining conditions to enhance surface quality, thereby improving overall process efficiency and product performance.
E
Among the tools studied, CBN inserts demonstrated superior performance in maintaining surface roughness and minimizing tool wear
[30,31]. Moreover, by utilizing the RSM and Taguchi method of the experiment, a quadratic model has been developed with a 95 %
confidence level. It is experimentally revealed that producing heat at a high-temperature adhesion of the chip is responsible for tool
wear in the production of titanium alloy, and cutting speed control is required to extend tool life [32,33]. Also, the type of tool
Rmaterial, cutting speed, and feed rate are all seen to be variables that affect the tool’s life. High cutting speeds and substantial uncut
chip thicknesses are effectively investigated for Ti-6Al-4V alloy [34]. In the 95 % confidence intervals of the analyzed parameters, the
predicted model can be utilized to properly forecast the outcomes of the machining of AISI 1040 steel [35]. According to the study, the
stress condition near the tooltip changes as cutting speeds rise, this causes the fracture propagation in the shear zone to shift from the
tooltip to the free surface of the deformed chip. The main reason for the chip’s shift in fracture initiation and propagation is seen to be
what led to its transition from a discontinuous to a segregated continuous morphology [36].
This study investigates the factors influencing surface roughness during the machining of titanium alloy, with a particular focus on
optimizing machining parameters. The analysis reveals that the feed rate is the most critical factor, contributing to 41.69 % of the
overall impact on surface roughness. Following the feed rate, cutting speed and depth of cut also play significant roles in determining
the quality of the machined surface. Through a systematic approach, the research identifies the optimal conditions for machining
titanium alloy: employing a high cutting speed, reducing the feed rate, and using a shallower depth of cut. These findings provide
valuable insights for improving surface finish, enhancing machining efficiency, and ensuring the production of high-quality compo-
nents in industries where titanium alloys are widely used [37]. However, it is also noted that prolonged low cutting rates can lead to
material adhesion to the tool, negatively affecting the machining process. Interestingly, the observed material behaviours align closely
with the manufacturer’s recommended cutting conditions, suggesting that the ideal settings for machining titanium alloys are
consistent with industry standards. Cemented carbide, ceramic tools, and CBN cutting tools are frequently used for most hard materials
machining due to their lower cost [38]. When working with titanium alloys, standard tools are not seen to be performed well.
Therefore, in this study, a novel tool material called binder less cubic boron nitride (BCBN) is utilized to mill a common titanium alloy
2
S. Hossain et al. H e l i y o n 11 (2025) e41051
called Ti-6Al-4V at high speeds [39].
The above discussion highlights the turning operations on various alloys by considering different cutting parameters with various
cutting conditions. However, especially for titanium alloy, there are very few investigations which deals with the turning operation of
Ti-6Al-4V alloy in dry condition by using CNMG 432-TF IC907 and CNMG 120408-TF IC907 CNC carbide alloy inserts in order to
achieve minimum surface roughness and optimum cutting temperature. Therefore, this study experimentally investigates the optimal
cutting parameters, particularly focusing on minimizing cutting temperature and surface roughness, for the hard-turning of titanium
alloy (Ti-6Al-4V) under dry conditions on a CNC lathe. The aim is to achieve the lowest possible cutting temperature and surface
roughness, thereby enhancing the machinability of this challenging material. The present work has a significant implication in the dry
D
turning of Ti-6Al-4V alloy by CNC lathe with CNMG 432-TF IC907 and CNMG 120408-TF IC907 CNC carbide alloy inserts. Addi-
tionally, the present research would have a contributing effect with novelty in the fields of automotive, aerospace, biomedical, ro-
botics, shipbuilding, and chemicals industries due to not only the high-strength and remarkably lightweight properties of Ti-6Al-4V
alloy but also the wide practical applicability.
The remainder of the article is structured as follows: Section 2outlines the experimentaEl methodology employed in this research,
Section 3presents the results and discussion of various analysis and tests along with their implications, and Section 4concludes with a
summary of the key findings and their significance.
2. Experimental methodology
T
The experimental methodology for optimizing cutting temperature and surface roughness in CNC turning of Ti-6Al-4V alloy using
RSM involves a systematic approach to design, execute, and analyze the machining experiments. Fig. 1shows the overall flowchart of
CNC dry turning process for optimizing cutting temperature and surface roughness in Ti-6Al-4V alloy.
C
2.1. Material and tools
This study focuses on the machining of Ti-6Al-4V alloy, a material selected for its exceptional strength-to-weight ratio and
remarkable corrosion resistance, attributes that mAake it indispensable in various high-performance industries [40,41]. The experi-
mental work was conducted on a CNC lathe (Model CK6136A-2, GSK), equipped with a 5.5 kW motor, capable of delivering precise and
consistent machining performance. The workpiece, a raw Ti-6Al-4V alloy rod with dimensions of 50 mm in diameter and 600 mm in
length, was machined using CNMG 432-TF IC907 and CNMG 120408-TF IC907 CNC carbide alloy inserts with PCKNR 2020K12 tool
holder, renowned for their exceptional wear resistance and thermal stability. These properties are crucial for maintaining tool integrity
during the demanding conditions asRsociated with machining titanium alloys. The inserts have the following specifications, insert
dimensions 12.70 mm, thickness 4.76 mm, nose radius 0.80 mm. These inserts allow for a broad feed rate range, from 0.08 mm to 0.35
mm, facilitating the exploration of a wide range of cutting conditions. The turning operations were performed using a PLCNR 2020M12
tool holder, which ensured precise and stable positioning of the inserts during machining. Fig. 2illustrates the detailed geometry of the
carbide alloy insert and tool holder. Table 1presents the mechanical properties of Ti-6Al-4V alloy, which are critical for understanding
T
its machinability and influence on final part properties, providing essential context for its behavior during the machining process.
2.2. Experimental design and machining process
E
This study employs a Central Composite Design (CCD) within the framework of RSM to systematically investigate the influence of
R
Fig. 1. Flowchart of CNC dry turning process for optimizing cutting temperature and surface roughness in Ti-6Al-4V alloy.
3
S. Hossain et al. H e l i y o n 11 (2025) e41051
D
E
T
Fig. 2. (a) Geometry of CNMG 120408-TF carbide alloy inserts (b) CNMCG 120408-TF carbide alloy inserts (c) Geometry of PCKNR 2020K12 tool
holder (d) PCKNR 2020K12 tool holder with CNMG 120408-TF carbide alloy inserts.
Table 1
Mechanical properties of Ti-6Al-4V alloy [33]. A
Modulus of Elasticity Yield strength, MPa Tensile Elongation Reduction of Area Hardness
Strength, MPa Min Brinell, MPa
113.8 880 ≥550 ≥14 36 % ≥334
R
key cutting parameters on the machining of Ti-6Al-4V alloy. The parameters explored include cutting speed (Vc), feed rate (f), and
depth of cut (DOC), chosen due to their substantial impact on both cutting temperature and surface roughness. The experimental
design was meticulously crafted, with Table 2detailing the factor levels for each parameter. These levels were carefully selected based
on the cutting tool manufacturer’s recommendations, ensuring they are well-suited for machining titanium alloys under dry condi-
tions, which is critical forT maintaining tool integrity and workpiece quality. The primary objective of this research was to identify the
optimal machining parameters that could be applied to a low-capacity CNC lathe, a setting that presents unique challenges in precision
and thermal management. By utilizing advanced statistical quality control tools, the study aimed to enhance the machinability of
titanium alloys, focusing on minimizing cutting temperature and improving surface finish. The findings contribute valuable insights
E
into the effective control of machining conditions, ensuring that even with limited equipment capacity, high-quality results can be
achieved in the manufacturing of titanium alloy components.
This study systematically explores the influence of key cutting parameters cutting speed, feed rate, and depth of cut on the
machining of Ti-6Al-4V alloy, a material known for its exceptional hardness and industrial relevance. As detailed in Table 2, the
Rparameters were varied within specific ranges: cutting speeds from 88 to 120 m/min, feed rates between 0.08 and 0.15 mm/rev, and
depths of cut from 0.10 to 0.20 mm. The cutting parameters such as cutting speed, feed rate, and depth of cut were selected based on
preliminary experiments and existing literature related to CNC turning of Ti-6Al-4V alloy. The ranges are chosen to balance material
removal rate, surface finish, and tool life, while considering the challenging nature of machining titanium alloys. Despite the chal-
lenging nature of machining Ti-6Al-4V, which demands careful selection of conditions to ensure optimal results, the study demon-
strates that a high cutting speed paired with a low depth of cut yields superior outcomes. The experiments, conducted using a CNC
lathe, were designed to assess how these parameters affect surface finish and temperature at the chip-tool interface, with carbide
inserts employed as the cutting tool. Through RSM, the research aims to optimize these cutting conditions, emphasizing the importance
of achieving both a high-quality surface finish and efficient thermal management during machining operations [42].
In dry cutting, maintaining the appropriate cutting parameters for machining hard materials like Ti-6Al-4V is particularly
Table 2
Attribution of the level to the factors.
Level Cutting Speed, Vc (m/min) Feed Rate, f (mm/r) Depth of Cut, DoC (mm)
1 (low) 88 0.08 0.10
2 (medium) 105 0.10 0.15
3 (high) 120 0.15 0.20
4
S. Hossain et al. H e l i y o n 11 (2025) e41051
challenging. This study leverages RSM to identify the optimal machining conditions, ensuring the best possible outcomes for titanium
alloy machining in a dry state [43]. By addressing the difficulties associated with dry cutting of hard materials, this experiment
provides valuable insights and practical solutions for enhancing machining performance and efficiency in industrial applications. In
this experiment, temperature values were measured using a digital multimeter connected to a thermocouple system. The recorded
temperatures were initially in millivolts and subsequently converted into degrees Celsius using the K-type thermocouple formula. This
study specifically aimed to optimize both the cutting temperature and surface roughness of Ti-6Al-4V alloy by systematically varying
the cutting parameters and applying RSM. The results indicated that the tool-chip interface temperature exceeded 500 ◦C during dry
machining, a condition that significantly impacts the machining process. Despite the high temperatures, the surface finish achieved
was approximately 0.25 μm, demonstrating the effectiveness of the selected cutting parameters and the r D obustness of the optimization
process. The high temperatures observed in this study are typical for machining titanium alloys, where the thermal conductivity is low,
leading to a concentration of heat at the cutting interface. This can result in rapid tool wear and degradation of surface quality if not
properly managed. By employing RSM, the study not only identified the optimal cutting conditions but also provided a deeper un-
derstanding of the thermal effects in dry-state machining of Ti-6Al-4V alloy. The findings cEontribute valuable insights into improving
machining practices, ensuring that even with the inherent challenges of working with hard materials, high precision and efficiency can
be maintained.
Fig. 3 presents a photometric view of the CNC lathe setup, highlighting the integration of a multimeter (Model: 33A TRMS)
connected to a thermocouple for precise temperature measurement, alongside a surface roughness tester. In this setup, temperature
T
data were initially recorded in millivolts by the multimeter and later converted to degrees Celsius using the standard conversion
formula for a K-type thermocouple. The machining process was conducted using a CNC lathe, specifically chosen for turning operations
on the Ti-6Al-4V alloy. To maintain a consistent surface speed during the operation, the G96 code was employed, ensuring uniform
cutting conditions across the workpiece. The detailed CNC turning programs used in this study are provided below, highlighting the
C
specific parameters and commands implemented to optimize the machining process. These programs were carefully designed to
manage the thermal effects inherent in machining Ti-6Al-4V, ensuring precise control over the cutting environment and ultimately
contributing to improved surface finish and tool life.
Program for CNC turning operation.
A
N0000 G00 X100
N0010 G00 Z200
N0020 T0101
N0030 M03 G96 S88
N0040 G00 X70
R
N0050 G00 Z4
N0060 G01 X34.85 F0.08
N0070 G01 Z-50 F0.08
N0080 G00 X70
N0090 G00 Z4
N0100 M05 T
N0100 M30
E
R
Fig. 3. Experimental setup: (a) Ti-6Al-4V alloy rod (b) CNC lathe Machining setup (c) Surface roughness measuring by roughness tester (d)
Temperature measuring setup.
5
S. Hossain et al. H e l i y o n 11 (2025) e41051
Surface roughness values were measured using a roughness testing machine by Taylor Hobson (Model: Surtronic S-128) after
machining, as depicted in Fig. 3(c). In practical applications, a lower Ra value indicates a superior surface finish, with values closer to
zero being ideal. This study focused on measuring the arithmetic mean deviation of the roughness profile, commonly referred to as Ra,
which serves as a crucial indicator of surface roughness. The objective was to identify an Ra value that meets the standards for practical
and industrial use across all samples. The roughness assessment covered a range of Ra values from 10 μm to 100 μm, with a cut-off
length of 0.80 mm and a standardized x-axis length of 4 mm for all samples. To ensure reliability, data were collected three times
at different positions for each sample. For each turning operation, the arithmetic mean value of surface roughness (Ra) was recorded.
In this study, surface roughness was measured using the arithmetic mean roughness (Ra), in accordance with the guidelines
D
provided by ISO 4287:1997, which defines the surface texture of machined components. The Ra parameter represents the average
deviation of the surface profile from the mean line over the evaluated length. According to ISO 4287, the acceptable surface roughness
for precision components is typically in the value below 1.6 μm, depending on the specific application. For this research, we aimed to
achieve Ra values below this range, with a particular focus on minimizing roughness to improve surface finish and part performance.
The lowest Ra value achieved in this study was 0.19 μm, which exceeds the ISO standard forE surface finish quality, making the findings
highly relevant for industrial applications requiring superior surface integrity.
Table 3presents the cutting parameters and corresponding experimental results for this study. The table illustrates the randomized
run schedule used for the coded factors in the experimental design. The actual cutting parameters include cutting speed (Vc) in m/min,
feed rate (f) in mm/min, and depth of cut (DOC) in mm, alongside the response variables such as surface roughness (Ra) in μm and
T
temperature in millivolts (mV). The RSM was employed in a systematic six-step process to determine the optimal responses. Data on
the response variables were collected from each turning operation, utilizing appropriate instruments like a surface roughness tester
and a multimeter. Subsequently, RSM and analysis of variance (ANOVA) were applied to the independent input variables to assess their
significance in affecting the desired outcomes.
C
Surface roughness values are directly collected by the Surtronic S-128 machine and at a time, temperatures are collected by using
the K-type thermocouple system in millivolt. Then, the millivolt is converted to temperature by using the following formula:
1oC=0.0395mV (1)
The present study uses the following equation wAhich deals with the cutting parameters such as speed, feed rate, and depth of cut.
The output named as Y defines the machinability of Ti-6Al-4V alloy in terms of temperature and surface roughness. This relationship is
given in the following manner:
Y=F(Vc,f,DoC)+eij (2)
The function F represents a nonR-linear quadratic mathematical model. Given that RSM is widely recognized as a powerful
Table 3
Cutting parameters of CNC turning operation.
T
Ru Coded Factors Actual Factors Response Variables
x1 x2 x3 Vc m/min f, DoC, mm Ra, Temp, mv Temp,
mm/rev μm oC
1 E (cid:0) 1 (cid:0) 1 1 88 0.08 0.2 0.59 33 835.44
2 1 0 1 120 0.1 0.2 0.57 31 784.81
3 1 0 0 120 0.1 0.15 0.45 27 683.54
4 (cid:0) 1 0 (cid:0) 1 88 0.1 0.1 0.55 26 658.23
5 (cid:0) 1 (cid:0) 1 (cid:0) 1 88 0.08 0.1 0.49 30 759.49
6 1 1 0 120 0.15 0.15 0.41 31 784.81
R 7 1 (cid:0) 1 0 120 0.08 0.15 0.33 29 734.18
8 0 (cid:0) 1 0 105 0.08 0.15 0.35 26 658.23
9 (cid:0) 1 1 1 88 0.15 0.2 0.48 32 810.13
10 0 (cid:0) 1 1 105 0.08 0.2 0.45 32 810.13
11 (cid:0) 1 1 (cid:0) 1 88 0.15 0.1 0.35 30 759.49
12 0 1 0 105 0.15 0.15 0.34 31 784.81
13 1 (cid:0) 1 1 120 0.08 0.2 0.29 28 708.86
14 1 (cid:0) 1 (cid:0) 1 120 0.08 0.1 0.19 24 607.59
15 1 1 (cid:0) 1 120 0.15 0.1 0.26 25 632.91
16 1 0 (cid:0) 1 120 0.1 0.1 0.34 30 759.49
17 (cid:0) 1 0 1 88 0.1 0.2 0.38 33 835.44
18 0 0 0 105 0.1 0.15 0.41 35 886.08
19 0 (cid:0) 1 (cid:0) 1 105 0.08 0.1 0.39 31 784.81
20 1 0 0 120 0.1 0.15 0.51 28 708.86
21 1 1 1 120 0.15 0.2 0.48 26 658.23
22 0 0 1 105 0.1 0.2 0.51 25 632.91
23 0 1 (cid:0) 1 105 0.15 0.1 0.55 26 658.23
24 (cid:0) 1 (cid:0) 1 0 88 0.08 0.15 0.51 29 734.18
25 0 0 (cid:0) 1 105 0.1 0.1 0.44 30 759.49
26 0 1 1 105 0.15 0.2 0.39 32 810.13
27 (cid:0) 1 1 0 88 0.15 0.15 0.4 33 835.44
6
S. Hossain et al. H e l i y o n 11 (2025) e41051
mathematical modeling and statistical analysis tool, it is particularly effective for optimizing input parameters (independent variables)
in cutting systems. RSM not only enhances these parameters but also provides predictive insights and clarifies the relationships be-
tween input variables and their corresponding responses [44,45]. The RSM approach typically includes three phases. In the first stage,
physical experiments are performed by creating an experimental combination of parameters to obtain the reactive values. This reduces
the effort since fewer and more effective studies are carried out than would be necessary with conventional approaches. According to
the findings of the investigation, the mathematical model created enables a rapid prediction of unknown intermediate reaction values.
In the second stage, a second-degree polynomial or an exponential function is defined as the input parameter of the responses obtained
and their relationships. The third stage involves predicting the best locations by using various techniques such as surface graphing and
D
ANOVA. In the present work, response surface methodology based second order mathematical model is given in the following way:
∑3 ∑3 ∑3
Y=ao + aiXi + aiiX2
i
+ aijXiXj (3)
i=1 i=1 i<j
E
Above this equation (3), here constant value is ao and ai is coefficient of rectilinear, aii is quadratic polynomial, and aij indicates the
cross-product terms. In addition, Xi indicates the function coded variables also the coded variables are used in this study as a machining
parameter randomly. The coded variables Xi, where i =1, 2, 3, 4 … … … are found in the following transformation equations:
Vc-Vc0
X1 =
ΔVc
T (4)
(cid:0) )/
X2 = f-f0 Δf (5)
X3 =(DoC-DoC0 )/ΔDoC C (6a)
In this study, cutting parameters including speed (Vc), feed rate (f), and depth of cut (DoC) are denoted by the symbols X1, X2, and X3,
respectively. The baseline levels of these factors are represented by Vc0, f0, and DoC0, with their incremental values expressed as ΔVc,
Δf, and ΔDoC Both surface roughness and tool-chip interface temperature, critical indicators of machining performance, are directly
A
influenced by these cutting parameters. Table 3highlights that in the hard turning of titanium alloy, cutting speed and depth of cut
emerge as the most impactful factors. For instance, when operating at a low cutting speed of 88 m/min combined with a high depth of
cut of 0.20 mm, the resulting cutting temperature reaches approximately 835 ◦C. In contrast, increasing the cutting speed to 120 m/
min while reducing the depth of cut to 0.10 mm significantly lowers the temperature to around 607 ◦C, reflecting a substantial 27 %
reduction in thermal output. FurthermRore, under these optimized conditions cutting speed at 120 m/min, feed rate at 0.08 mm/rev,
and depth of cut at 0.10 mm the surface roughness is minimized to approximately 0.19 μm. This study underscores the importance of
optimizing cutting parameters to achieve both lower cutting temperatures and superior surface finishes in the machining of titanium
alloys.
3. Results and discussiTon
When machining Ti-6Al-4V alloys, the elevated cutting temperature at the tool-chip interface leads to significant tool wear, reduced
process accuracy, and increased surface roughness and production costs. The surface roughness values obtained in our study (mini-
mum Ra =0E.19 μm) show a significant improvement compared to the findings of Sulaiman et al. (2013), where the minimum Ra value
was 0.38 μm. Our results indicate a 50 % reduction in surface roughness. Under similar cutting conditions, with a cutting speed (Vc) of
120 m/min and a feed rate (f) of 0.15 mm/rev, Sulaiman et al. reported surface roughness values ranging from 0.80 to 1.47 μm,
whereas our study achieved values between 0.26 and 0.48 μm [46]. The high tool-chip interface temperature is a major factor
Rinfluencing tool wear, as most of the heat generated during the machining of hard materials like Ti-6Al-4V is concentrated in this
region. We compared our findings on cutting temperature with those reported by Kumar et al. (2013), who investigated the thermal
effects during titanium machining under different conditions. In our study, at a cutting speed (Vc) of 120 m/min and a feed rate (f) of
0.08 mm/rev, the cutting temperature reached 607 ◦C at optimal settings. In contrast, Kumar et al. observed a cutting temperature of
198 ◦C at a cutting speed of 75 m/min and a feed rate of 0.25 mm/rev. These differences highlight the significant impact of cutting
parameters on thermal behavior during machining, with our study demonstrating higher temperatures at increased speeds and
reduced feed rates [47]. This excessive heat not only increases tool wear but also negatively impacts product quality and raises
production costs. While wet machining can mitigate some heat generation, it introduces other challenges. Therefore, this study focuses
on selecting optimal cutting parameters to achieve efficient dry machining of Ti-6Al-4V alloy while minimizing temperature. A
thermocouple digital multimeter was utilized to measure the tool-chip interface temperature, with the recorded values detailed in
Table 1. RSM was employed to analyze and optimize these temperature data.
3.1. Analysis of variance (ANOVA)
The ANOVA technique is employed to assess experimental data and quantify the impact of input parameters on various results
obtained from the machining process [47]. For this analysis, Minitab-19, a widely utilized statistical software in engineering research,
was used to process and interpret the collected data [4,21]. The ANOVA table consists of components such as the sum of squares and
degrees of freedom. The F ratio, calculated from the mean squares, reflects the ratio of the variance between group means to the
7
S. Hossain et al. H e l i y o n 11 (2025) e41051
variance within groups. Specifically, the mean square is derived by dividing the sum of squares by the corresponding degrees of
freedom. Table 4presents the design matrix and experimental data organization using Minitab software, following the default Yates
order, which sequences the experimental data systematically. The run order reflects the randomized sequence of experiments, while
the Block Number identifies the block assignment for each treatment row. The columns for cutting parameters speed (Vc), feed rate (f),
and depth of cut (DoC) detail the settings or levels applied during each experiment. "FITS1” denotes the fitted run, and "RESI1”
represents the residuals. In Table 4, the lowest residual values correlate with the lowest temperature readings achieved under optimal
cutting parameters.
Table 5presents the coded coefficients for temperature, where "Coef” refers to the coefficient column, representing half of the
D
resulting values. "SE Coef” denotes the standard error of the coefficient, with smaller SE Coef values indicating a more precise estimate.
Notably, the parameters Vc, f, and DoC*DoC exhibit higher precision based on their SE Coef values. The "T-value” represents the t-
distribution, where a larger T-value suggests a stronger likelihood of statistical significance. Additionally, the "P-value” represents the
p-distribution; values below 10 % across the board indicate a 90 % confidence level for the parameters, making cutting speed (Vc) and
feed rate (f) significant, as evidenced by a P-value of 0.002 for the interaction between VEc and f. The "VIF” column stands for the
variance inflation factor, with values around 1 indicating minimal multicollinearity among the factors. Table 6provides a model
summary. The standard deviation of residuals, denoted as "S" is 55.9089. The R-sq value, at 74.41 %, reflects the proportion of variance
in the response explained by the model, indicating a good fit. The adjusted R-sq (R-sq adj) is 51.37 %, offering a modified measure of
fit, accounting for the number of predictors. The relatively small difference between R-sq and R-sq adj suggests that irrelevant factors
T
are minimal, affirming the model’s significance. However, the R-sq (pred) value, used for predicting new observations, is 0 %, sug-
gesting limitations in predictive capability.
Table 7presents the results of an Analysis of Variance (ANOVA) conducted using Minitab-19 software, a highly regarded statistical
tool for analyzing experimental data and assessing the influence of various input parameters, particularly in engineering studies. The
C
ANOVA table includes critical elements such as degrees of freedom (DF), adjusted sequential sum of squares (Adj SS), and adjusted
mean square (Adj MS) the latter being calculated by dividing the sum of squares by the corresponding degrees of freedom. Addi-
tionally, the table features the F-value, which quantifies the ratio of the mean square for each factor to the mean square of the
experimental error, and the P-value, which indicates the statistical significance of the results. The Percentage Contribution Rate (PCR)
in Table 7highlights the influence of parameters likAe cutting speed, feed rate, and depth of cut in optimizing machining performance.
When considered as a single parameter, feed rate is the highest contributor in PCR with a significant value of 4.15 %, while the lowest
PCR of 0.61 % is due to cutting speed. This analysis was performed at a significance level of α =0.05, ensuring a 95 % confidence
interval. The P-values in Table 7underscore the significance of cutting speed (Vc) and feed rate (f) as primary factors influencing the
outcomes. Interestingly, the interaction between cutting speed and feed rate yields an F-value associated with a P-value of 0.08,
suggesting a confidence level of 78.9 R%. These findings highlight the nuanced role of cutting parameters and their interactions in the
machining process, emphasizing the importance of statistical analysis for optimizing machining conditions.
Temperature(◦ C)=-1143+16.7Vc+14297f+4227DoC
+0.0089Vc*Vc-1802f*f-11624DoC*DoC-152.6Vc*f-19.8Vc*DoC+12658f*DoC (6b)
T
Fig. 4illustrates the Pareto chart of standardized effects, highlighting the significance of various factors. The interaction between
factors A and B crosses the red dotted line, indicating statistical significance at a 95 % confidence level. Here, factor A represents the
cutting speed (Vc), and factor C represents the DoC. The most influential factor is the interaction between cutting speed (A) and feed
E
Table 4
Minitab software design matrix of fit and residuals for temperature.
Std Run Pt Blocks Vc m/min f DoC mm Temp, FITS1 RESI1
ROrder Order Type mm/rev ◦c
7 1 1 1 88 0.15 0.2 886.076 899.821 (cid:0) 13.745
9 2 (cid:0) 1 1 77.091 0.115 0.15 835.443 829.14 6.3033
18 3 0 1 104 0.115 0.15 759.494 770.435 (cid:0) 10.941
11 4 (cid:0) 1 1 104 0.0561 0.15 708.861 769.293 (cid:0) 60.431
12 5 (cid:0) 1 1 104 0.1738 0.15 759.494 759.089 0.4045
17 6 0 1 104 0.115 0.15 784.81 770.435 14.3747
1 7 1 1 88 0.08 0.1 734.177 689.538 44.6394
10 8 (cid:0) 1 1 130.9 0.115 0.15 658.228 724.559 (cid:0) 66.330
6 9 1 1 120 0.08 0.2 810.127 767.754 42.3723
3 10 1 1 88 0.15 0.1 810.127 810.053 0.0735
4 11 1 1 120 0.15 0.1 658.228 608.628 49.5996
13 12 (cid:0) 1 1 104 0.115 0.065 607.595 676.622 (cid:0) 69.026
19 13 0 1 104 0.115 0.15 708.861 770.435 (cid:0) 61.574
5 14 1 1 88 0.08 0.2 683.544 690.698 (cid:0) 7.1538
8 15 1 1 120 0.15 0.2 632.911 635.105 (cid:0) 2.1936
15 16 0 1 104 0.115 0.15 759.494 770.435 (cid:0) 10.941
20 17 0 1 104 0.115 0.15 835.443 770.435 65.0077
2 18 1 1 120 0.08 0.1 886.076 829.885 56.1908
16 19 0 1 104 0.115 0.15 784.81 770.435 14.3747
14 20 (cid:0) 1 1 104 0.115 0.2341 708.861 699.861 8.9993
8
S. Hossain et al. H e l i y o n 11 (2025) e41051
Table 5
Coded coefficient for temperature.
Term Coef SE Coef T-Value P-Value VIF
Constant 770.4 22.8 33.79 0 ​
Vc (cid:0) 31.1 15.1 (cid:0) 2.06 0.067 1
f (cid:0) 3 15.1 (cid:0) 0.2 0.845 1
DoC 6.9 15.1 0.46 0.658 1
Vc*Vc 2.3 14.7 0.15 0.881 1.02
f*f (cid:0) 2.2 14.7 (cid:0) 0.15 0D.884 1.02
DoC*DoC (cid:0) 29.1 14.7 (cid:0) 1.97 0.077 1.02
Vc*f (cid:0) 85.4 19.8 (cid:0) 4.32 0.002 1
Vc*DoC (cid:0) 15.8 19.8 (cid:0) 0.8 0.442 1
f*DoC 22.2 19.8 1.12 0.289 1
E
Table 6
Model summary.
S R-sq R-sTq (adj) R-sq (pred)
55.9089 74.41 % 51.37 % 0.00 %
Table 7 C
Analysis of Variance (ANOVA) result from Minitab-19 software.
Source DF Adj SS Adj MS F-Value P-Value PCR (%)
Model 9 0.088001 0.009778 0.73 0.678 22.36
Linear 3 0.02604A0.00868 0.65 0.603 6.61
Vc 1 0.002433 0.002433 0.18 0.679 0.61
f 1 0.016363 0.016363 1.22 0.296 4.15
DoC 1 0.007245 0.007245 0.54 0.48 1.84
Square 3 0.059323 0.019774 1.47 0.281 15.07
Vc*Vc 1 0.000092 0.000092 0.01 0.936 0.023
f*f 1 R0.009379 0.009379 0.70 0.423 2.38
DoC*DoC 1 0.044882 0.044882 3.34 0.098 11.40
2-Way Interaction 3 0.002637 0.000879 0.07 0.977 0.67
Vc*f 1 0.001012 0.001012 0.08 0.789 0.25
Vc*DoC 1 0.001512 0.001512 0.11 0.744 0.38
f*DoC 1 0.000113 0.000113 0.01 0.929 0.028
Error T10 0.134374 0.013437 ​ ​ 34.15
Lack-of-Fit 5 0.054891 0.010978 0.69 0.653 ​
Pure Error 5 0.079483 0.015897 ​ ​ ​
Total 19 0.222375 ​ ​ ​ 100.00
Regression eqEuation of temperature which represents a model for finding out the predicted response by uncoded units.
R
Fig. 4. Pareto chart of the standardized effects.
9
S. Hossain et al. H e l i y o n 11 (2025) e41051
rate (B), denoted as AB, which exceeds the reference line at 2.228. This indicates that the combined effect of these two parameters has a
substantial impact on temperature, more than any single factor alone. These two factors have a substantial impact on the temperature
during the machining of Ti-6Al-4V alloy. Cutting speed alone is the next significant factor. Its standardized effect is also above the
reference line, signifying that changes in cutting speed strongly affect the temperature, corroborating the trend observed in the main
effects plot. The quadratic term for DoC is also significant, suggesting that the non-linear relationship between depth of cut and
temperature. The interaction between feed rate and DoC, labelled BC, is another notable factor.
Fig. 5presents the residual plots for temperature in degree Celsius (◦C). The normal probability plot closely aligns with the straight
line, indicating no significant concerns in the chart, though two unusual observations deviate slightly. Most points are consistently
D
distributed above and below zero, and the remaining points are evenly spread within the bounds of the two outliers. The histogram of
residuals exhibits a bell-shaped curve, suggesting a reasonably normal distribution. The plot of residuals versus observation order
shows no discernible pattern. Given the challenging nature of machining titanium alloy due to its inherent mechanical properties,
optimizing cutting parameters is crucial for precision manufacturing and cost efficiency. Advanced technology continually seeks the
optimal cutting operation at the lowest cost. Fig. 4reveal that cutting speed and DoC signEificantly influence the machining process.
This study demonstrates that high cutting speeds combined with low DoC are preferable for machining titanium alloy, as they result in
lower temperatures in the cutting zone.
Fig. 6provides a contour plot illustrating the relationship between feed rate, cutting speed, and the resulting tool-chip interface
temperature during the machining of Ti-6Al-4V alloy. The analysis is conducted at a constant depth of cut (DoC =0.15 mm), revealing
T
that temperature remains relatively low when both feed rates and cutting speeds are minimal. As these parameters increase, the
temperature initially rises but subsequently begins to decrease, ultimately stabilizing within the range of 600–650 ◦C. This stability is
most evident when the cutting speed ranges from 110 to 120 m/min, and the feed rate is between 0.12 and 0.16 mm/rev. The findings
suggest that in the dry machining of Ti-6Al-4V alloy, maintaining a high cutting speed of 120 m/min, combined with a feed rate of 0.14
C
mm/rev, ensures the most stable temperature conditions. Further analysis in Fig. 7indicates that while temperature tends to rise with
an increased DoC, it can be effectively stabilized by keeping the feed rate constant at 0.115 mm/rev, using high cutting speeds of 120
m/min, and adopting a low DoC of 0.08 mm. This study underscores that, despite the inherent challenges posed by the hardness of
titanium alloys, optimal machining conditions characterized by a balanced combination of high cutting speeds, appropriate feed rates,
and controlled depth of cut can be achieved even wAith a low-capacity CNC lathe.
This study investigates the impact of cutting parameters on tool-chip interface temperature during the machining of Ti-6Al-4V alloy
with carbide tools. The experimental results reveal that cutting temperature is profoundly affected by both cutting speed and depth of
cut. Specifically, maintaining a low depth of cut in conjunction with a high cutting speed proves to be most effective in stabilizing and
minimizing the temperature. The contour plot depicted in Fig. 8illustrates that, at a constant cutting speed of 104 m/min, the tem-
perature increases with the depth of cRut but decreases as the feed rate is reduced. The optimal conditions for achieving the lowest tool-
T
E
R
Fig. 5. Residual plots for temperature (◦C).
10
S. Hossain et al. H e l i y o n 11 (2025) e41051
D
E
T
Fig. 6. Contour plot of temp (◦C) vs feed rate and speed.
C
A
R
T
E
R
Fig. 7. Contour plot of temp (◦C), vs depth of cut and speed.
chip interface temperature were identified as a depth of cut of 0.08 mm and a medium feed rate of 0.14 mm/rev. Notably, the use of a
high cutting speed of 120 m/min combined with the minimal depth of cut yielded a significant temperature reduction of 20 %–30 %.
These findings highlight the critical role of cutting parameters in optimizing thermal performance and suggest that precise control of
cutting speed and depth of cut can substantially enhance machining efficiency and tool longevity in high-temperature applications.
Fig. 9presents the Main Effects Plot for Tool-Chip Interface Temperature (◦C), highlighting the influence of three key machining
parameters cutting speed (Vc), feed rate (f), and depth of cut (DoC) on the average temperature experienced during machining. The
data demonstrates a pronounced decrease in temperature as cutting speed increases from 80 m/min to 120 m/min. This reduction is
attributed to the diminished contact time between the tool and the workpiece, which leads to a decrease in heat accumulation.
Conversely, the feed rate exhibits a more moderate impact on temperature, with a slight rise observed at intermediate values
(approximately 0.10 mm/rev) before decreasing at higher rates. This suggests that feed rate is less influential on temperature
compared to cutting speed and depth of cut. Furthermore, temperature reaches a peak at a medium DoC (around 0.15 mm) and
subsequently declines at both lower and higher depths. This behavior indicates the existence of an optimal DoC that minimizes
temperature, likely due to variations in cutting force distribution and heat dissipation mechanisms.
Fig. 10presents the interaction plot for tool-chip interface temperature, highlighting the intricate relationship between cutting
11
S. Hossain et al. H e l i y o n 11 (2025) e41051
D
E
T
Fig. 8. Contour plot of temp vs depth of cut and feed rate.
C
A
R
T
E
Fig. 9. Main effects plot for temperature.
Rspeed and depth of cut during the machining of titanium alloys. Despite the alloy’s substantial hardness, it can be effectively machined
at extremely high speeds, with testing conducted across a wide range from 300 m/min to 4400 m/min (5–75 m/s). Carbide tools
demonstrated robust performance under both high-speed (500 m/min) and very high-speed (above 600 m/min) conditions. This
analysis is further substantiated by real-time imaging and post-mortem micrographic examination of chips, which validate the pro-
posed hypotheses regarding chip formation in high-speed machining environments. The interaction plot underscores that both cutting
speed and depth of cut play pivotal roles in influencing tool-chip interface temperature. Elevated temperatures correlate with
increased tool wear and deterioration in surface finish quality of the machined parts. Therefore, effective management of cutting speed
and depth of cut is crucial in the dry machining of titanium alloys to mitigate adverse effects and enhance machining efficiency.
The high thermal stresses in dry conditions underscore the importance of selecting optimal cutting parameters speed, feed, and
depth of cut to ensure efficient and precise machining, as demonstrated in this experiment. In the machining of titanium alloys, it has
been observed that operating at low cutting speeds, which are not ideal for this material, leads to excessive heat generation in the
cutting zone. This elevated temperature at the tool-chip interface, along with the resulting surface roughness, is directly influenced by
cutting parameters such as speed, feed, and depth of cut. In this study, the RSM was employed to identify the optimal and most
significant cutting parameters. Fig. 11presents the surface roughness profile and data obtained from the roughness tester software,
offering a detailed analysis of the surface finish achieved under various machining conditions.
The surface roughness values (Ra), as summarized in Table 3, were rigorously analyzed and optimized using RSM and statistical
quality control techniques. A comprehensive test strategy was developed to investigate the effects of cutting speed (Vc), feed rate (f),
and depth of cut (DoC) on both surface roughness and cutting temperature. The study was conducted in two phases: the first phase
12
S. Hossain et al. H e l i y o n 11 (2025) e41051
D
E
T
C
A
Fig. 10. Interaction plot for temperature.
utilized ANOVA to evaluate the individual and interactive effects of these variables, while the second phase focused on establishing
R
correlations between the process parameters. RSM was then employed to refine and optimize the results. The analysis led to the
identification of optimal machining conditions, with one sample achieving a remarkable Ra value of 0.19 μm, signifying an
T
E
R
Fig. 11. Surface roughness profile and data from roughness tester.
13
S. Hossain et al. H e l i y o n 11 (2025) e41051
exceptionally smooth surface finish. This comprehensive approach underscores the effectiveness of combining statistical and opti-
mization techniques to enhance machining performance and surface quality.
Surface roughness is profoundly affected by the strategic selection of cutting parameters. This study employed RSM to analyze
surface roughness data and identify the optimal machining conditions. Fig. 12 presents a contour plot depicting the relationship
between surface roughness, feed rate, and cutting speed. The analysis indicates that, with a constant depth of cut, surface roughness
generally decreases as both feed rate and cutting speed are increased. Fig. 13further illustrates that, at a constant feed rate of 0.115
mm/rev, surface roughness diminishes with higher values of both depth of cut and cutting speed. The experimental results suggest that
the best surface finish is achieved with a high depth of cut (0.16 mm) coupled with a high cutting speed (120 m/min). For machining
D
titanium alloys, a consistent and stable surface finish is realized when operating within cutting speeds of 115 m/min to 120 m/min, a
depth of cut between 0.14 mm and 0.16 mm, and a lower feed rate of approximately 0.10 mm/rev to 0.14 mm using carbide tool
inserts.
Fig. 14illustrates the contour plot for surface roughness as influenced by feed rate and depth of cut. The analysis shows that, with a
constant cutting speed of 104 m/min, surface roughness improves (i.e., decreases) as theE depth of cut increases and the feed rate
decreases. Utilizing RSM, this study identifies optimal cutting parameters for achieving superior surface finish during the machining of
Ti-6Al-4V alloy using carbide tool inserts. The RSM analysis reveals that the best surface roughness is attained with a cutting speed
ranging from 110 to 120 m/min, a depth of cut between 0.12 mm and 0.15 mm, and a feed rate of 0.06 mm/rev to 0.10 mm/rev.
Additionally, maintaining temperature stability is achieved when the cutting speed is kept between 110 and 120 m/min, with a feed
T
rate of approximately 0.12 mm/rev to 0.16 mm and a low depth of cut. The study concludes that optimal machining conditions for
titanium alloy are a cutting speed of 120 m/min, a feed rate of 0.14 mm/rev, and a depth of cut of 0.10 mm. These conditions provide
the best control over both temperature and surface roughness, leading to improved machining efficiency and reduced production costs.
Figs. 15 and 16display the main effects and interaction plots for surface roughness during the machining of Ti-6Al-4V under dry
C
conditions. The analysis indicates that optimal surface roughness is achieved with a low feed rate of 0.10 mm/rev, a high cutting speed
of 120 m/min, and a medium depth of cut of 0.14 mm when using carbide tools on a CNC lathe. For minimizing tool-chip interface
temperature and achieving superior surface finish, the optimal cutting parameters are identified as a cutting speed of 120 m/min, a
feed rate of 0.10 mm/rev, and a depth of cut of 0.10 mm. The RSM analysis reveals that these parameters significantly impact both the
quality of the machining outcomes and productiAon costs. This comprehensive approach underscores the importance of precise
parameter selection in optimizing both surface quality and thermal performance in dry machining of titanium alloys.
4. Conclusions
This experimental investigation eRmphasizes the significant role of Response Surface Methodology (RSM) in determining optimal
cutting conditions for titanium alloys, aimed at minimizing tool-chip interface temperature and better surface roughness. The major
findings of present research can be written in the following manner.
• Cutting speed and depth of cut were identified as significant factors influencing cutting temperature in the machining of Ti-6Al-4V
alloy. Low cutting spe T ed (88 m/min) combined with a high depth of cut (0.20 mm) resulted in a high cutting temperature of 835 ◦C
with a surface roughness of 0.59 μm, whereas a high cutting speed (120 m/min) with a low depth of cut (0.10 mm) reduced the
temperature to 607 ◦C with a surface roughness of 0.19 μm.
E
R
Fig. 12. Contour plot of surface roughness vs feed and speed.
14
S. Hossain et al. H e l i y o n 11 (2025) e41051
D
E
T
C
Fig. 13. Contour plot of surface roughness vs speed and depth of cut.
A
R
T
E
R
Fig. 14. Contour plot of surface roughness vs feed and depth of cut.
• The feed rate emerged as the most influential factor in increasing surface roughness and reducing machining time, while the depth
of cut predominantly affected the average tool-chip interface temperature. Surface finish was more sensitive to feed rate than
cutting speed, with lower feed rates (0.08 mm/rev) producing superior surface roughness (0.19 μm). Depth of cut (0.1–0.2 mm) had
minimal impact on surface roughness and machining time.
• The optimal machining parameters identified as resulted in a 27 % reduction in cutting temperature and achieved a minimum
surface roughness of approximately 0.19 μm, using a cutting speed of 120 m/min, a feed rate of 0.08 mm/rev, and a depth of cut of
0.10 mm.
• The RSM optimization process indicated that the optimum combination of cutting speed (120 m/min), feed rate (0.12 mm/rev),
and depth of cut (0.10 mm) yielded the lowest surface roughness of 0.19 μm.
15
S. Hossain et al. H e l i y o n 11 (2025) e41051
D
E
T
Fig. 15. Main effects plot for surface roughness.
C
A
R
T
E
R
Fig. 16. Interaction plot for surface roughness.
• According to the ANOVA, both surface roughness and cutting temperature were significant parameters, with cutting speed and feed
rate proving significant. The F-value for the interaction between cutting speed and feed rate (0.08) corresponded to a confidence
level of 78.9 %.
Future research should investigate the use of coolants or cryogenic techniques to reduce cutting temperatures and enhance tool
performance in high-speed titanium machining. Expanding the RSM-based optimization to other challenging materials, like Inconel,
and examining the long-term effects of cutting parameters on tool wear under varying conditions is recommended.
16
S. Hossain et al. H e l i y o n 11 (2025) e41051
CRediT authorship contribution statement
Shazzad Hossain: Writing – original draft, Methodology, Formal analysis, Conceptualization. Mohammad Zoynal Abedin:
Writing – review & editing, Supervision, Methodology, Conceptualization. Rotan Kumar Saha: Writing – original draft, Visualization,
Methodology, Investigation, Formal analysis, Conceptualization. Md Touhiduzzaman: Visualization, Validation. Md Jakir Hossen:
Writing – review & editing, Visualization.
Data availability
D
Data will be made available on request.
Funding information
E
This work did not receive any funding.
Declaration of competing interest
T
The authors declare that they have no known competing financial interests or personal relationships that could have appeared to
influence the work reported in this paper.
Acknowledgment C
The authors would like to acknowledge the Industrial and Production Engineering Department, DUET, Gazipur, Bangladesh and
Dhaka University of Engineering & Technology, Gazipur, Bangladesh for providing technical support to conduct this research work.
References A
[1] Amiruddin A, Lubis S. Effectiveness of CNC turning and CNC milling in machining process. International Journal of Economic, Technology and Social Sciences.
n.d.;2:575–583.
[2] I. Daniyan, I. Tlhabadira, K. Mpofu, A. Adeodu, Development of numerical models for the prediction of temperature and surface roughness during the machining
operation of titanium alloy (Ti6Al14V), RActa Polytechnica 60 (2020) 369–390, https://doi.org/10.14311/AP.2020.60.0369.
[3] Dayan G. Moses, R. Hari Kishore, V. Praveen, Experimental investigation of cutting parameters in CNC machining for surface roughness, temperature and MRR
for Ti alloys, Mater Today Proc 18 (2019) 2191–2196, https://doi.org/10.1016/j.matpr.2019.07.407. Elsevier Ltd.
[4] K.H. Hashmi, G. Zakria, M.B. Raza, S. Khalil, Optimization of process parameters for high speed machining of Ti-6Al-4V using response surface methodology,
Int. J. Adv. Manuf. Technol. 85 (2016) 1847–1856, https://doi.org/10.1007/s00170-015-8057-3.
[5] M. Ukamanal, C. Mishra, A.K. Sahoo, Temperature Distribution during AISI 316 Steel Turning under TiO 2-water Based Nanofluid Spray Environments, vol. 5,
2018, https://doi.org/10.1016/j.matpr.2018.06.459.
T
[6] A. Panda, Dsr, Dd, Machinability investigation and sustainability assessment in FDHT with coated ceramic tool, Steel and Composite Structures, An International
Journal 34 (2020) 681–698, https://doi.org/10.12989/scs.2020.34.5.681.
[7] N.K. Sahu, A.B. Andhare, S. Andhale, R.R. Abraham, Prediction of surface roughness in turning of Ti-6Al-4V using cutting parameters, forces and tool vibration,
in: IOP Conf Ser Mater Sci Eng, vol. 346, Institute of Physics Publishing, 2018, https://doi.org/10.1088/1757-899X/346/1/012037.
[8] M. Mia, M.A. Khan, N.R. Dhar, Study of surface roughness and cutting forces using ANN, RSM, and ANOVA in turning of Ti-6Al-4V under cryogenic jets applied
at flank aEnd rake faces of coated WC tool, Int. J. Adv. Manuf. Technol. 93 (2017) 975–991, https://doi.org/10.1007/s00170-017-0566-9.
[9] S.T. Alam, A.N.M.A. Tomal, M.K. Nayeem, High-speed machining of Ti–6Al–4V: RSM-ga based optimization of surface roughness and mrr, Results in
Engineering 17 (2023), https://doi.org/10.1016/j.rineng.2022.100873.
[10] I.A. Daniyan, I. Tlhabadira, K. Mpofu, R. Muvunzi, Numerical and experimental analysis of surface roughness during the milling operation of titanium alloy
Ti6Al4V, International Journal of Mechanical Engineering and Robotics Research 10 (2021) 683–693, https://doi.org/10.18178/ijmerr.10.12.683-693.
[11] F. Kara, Experimental and statistical investigation of the effect of nanoparticle minimum quantity lubrication (nano-MQL) method on cutting performance, Gazi
R
M{\"u}hendislik Bilimleri Dergisi 10 (2024) 102–113, https://doi.org/10.30855/gmbd.0705N08.
[12] F. Kara, N. Bulan, M. Akgün, U. Ko¨klü, Multi-objective optimization of process parameters in milling of 17-4 PH stainless steel using taguchi-based gray
relational analysis, Engineered Science 26 (2023), https://doi.org/10.30919/es961.
[13] O.O. Daramola, I. Tlhabadira, J.L. Olajide, I.A. Daniyan, E.R. Sadiku, L. Masu, et al., Process design for optimal minimization of resultant cutting force during
the machining of Ti-6Al-4V: response surface method and desirability function analysis, in: Procedia CIRP, vol. 84, Elsevier B.V., 2019, pp. 854–860, https://
doi.org/10.1016/j.procir.2019.04.185.
[14] S. Swain, I. Panigrahi, A.K. Sahoo, A. Panda, R. Kumar, Effect of tool vibration on flank wear and surface roughness during high-speed machining of 1040 steel,
Journal of Failure Analysis and Prevention 20 (2020) 976–994, https://doi.org/10.1007/s11668-020-00905-x.
[15] N.E. Karkalos, N.I. Galanis, A.P. Markopoulos, Surface roughness prediction for the milling of Ti-6Al-4V ELI alloy with the use of statistical and soft computing
techniques, Measurement (Lond) 90 (2016) 25–35, https://doi.org/10.1016/j.measurement.2016.04.039.
[16] M.S. Surya, G. Prasanthi, A.K. Kumar, V.K. Sridhar, S.K. Gugulothu, Optimization of cutting parameters while turning Ti-6Al-4 V using response surface
methodology and machine learning technique, International Journal on Interactive Design and Manufacturing 15 (2021) 453–462, https://doi.org/10.1007/
s12008-021-00774-0.
[17] C. Yao, J. Lin, D. Wu, J. Ren, Surface integrity and fatigue behavior when turning γ-TiAl alloy with optimized PVD-coated carbide inserts, Chinese Journal of
Aeronautics 31 (2018) 826–836, https://doi.org/10.1016/j.cja.2017.06.002.
[18] R. Munaro, A. Attanasio, A. Del Prete, Tool wear monitoring with artificial intelligence methods: a review, Journal of Manufacturing and Materials Processing 7
(2023), https://doi.org/10.3390/jmmp7040129.
[19] A.T. Abbas, N. Sharma, S. Anwar, F.H. Hashmi, M. Jamil, H. Hegab, Towards optimization of surface roughness and productivity aspects during high-speed
machining of Ti-6Al-4V, Materials 12 (2019), https://doi.org/10.3390/ma12223749.
[20] T.S. Ogedengbe, S. Abdulkareem, J.O. Aweda, Effect of coolant temperature on surface finish during turning of titanium alloy Ti6Al4V, International Journal of
Engineering Materials and Manufacture 3 (2018) 237–244, https://doi.org/10.26776/ijemm.03.04.2018.08.
[21] A. Saini, P. Chauhan, B.S. Pabla, S.S. Dhami, Multi-process parameter optimization in face milling of Ti6Al4V alloy using response surface methodology, Proc
Inst Mech Eng B J Eng Manuf 232 (2018) 1590–1602, https://doi.org/10.1177/0954405416673682.
17
S. Hossain et al. H e l i y o n 11 (2025) e41051
[22] R.N. Elshaer, A.A. El-Aty, E.M. Sayed, A.F. Barakat, A.S. Sobh, Optimization of machining parameters for turning operation of heat-treated Ti-6Al-3Mo-2Nb-2Sn-
2Zr-1.5Cr alloy by Taguchi method, Sci Rep 14 (2024), https://doi.org/10.1038/s41598-024-65786-8.
[23] A. Das, M.K. Gupta, S.R. Das, A. Panda, S.K. Patel, S. Padhan, Hard turning of AISI D6 steel with recently developed HSN2-TiAlxN and conventional TiCN coated
carbide tools: comparative machinability investigation and sustainability assessment, Journal of the Brazilian Society of Mechanical Sciences and Engineering
44 (2022), https://doi.org/10.1007/s40430-022-03445-7.
[24] A. Das, DSR and PA and PSK, Experimental investigation into machinability of hardened AISI D6 steel using newly developed AlTiSiN coated carbide tools under
sustainable finish dry hard turning, Proceedings of the Institution of Mechanical Engineers, Part E: Journal of Process Mechanical Engineering 236 (2022)
1889–1905, https://doi.org/10.1177/09544089221078137.
[25] N.K. Sahu, A.B. Andhare, Multiobjective optimization for improving machinability of Ti-6Al-4V using RSM and advanced algorithms, J Comput Des Eng 6
(2019) 1–12, https://doi.org/10.1016/j.jcde.2018.04.004.
[26] Y. Belbellaa, N. Kribes, M.A. Yallese, H. Lekmine, S. Boutabba, A. Bezazi, Comparative study to optimize surface roughnesDs of the titanium alloy Ti-6Al-4V by
applying Taguchi, RSM and TLBO methods, Periodica Polytechnica Mechanical Engineering 67 (2023) 1–11, https://doi.org/10.3311/PPme.17911.
[27] A.S. More, W. Jiang, W.D. Brown, A.P. Malshe, Tool wear and machining performance of cBN-TiN coated carbide inserts and PCBN compact inserts in turning
AISI 4340 hardened steel, J Mater Process Technol 180 (2006) 253–262, https://doi.org/10.1016/j.jmatprotec.2006.06.013.
[28] Aneiro FM, Branda˜o LC. Turning Hardened Steel Using Coated Carbide at High Cutting Speeds. vol. vol. 104. n.d.[.
¨
[29] T. Ozel, Y. Karpat, Predictive modeling of surface roughness and tool wear in hard turning using regression and neural networks, Int J Mach Tools Manuf 45
(2005) 467–479, https://doi.org/10.1016/j.ijmachtools.2004.09.007. E
¨
[30] T. Ozel, T.K. Hsu, E. Zeren, Effects of cutting edge geometry, workpiece hardness, feed rate and cutting speed on surface roughness and forces in finish turning of
hardened AISI H13 steel, International Journal of Advanced Manufacturing Technology 25 (2005) 262–269, https://doi.org/10.1007/s00170-003-1878-5.
[31] R. Kluz, W. Habrat, M. Bucior, K. Krupa, J. Sęp, Multi-criteria optimization of the turning parameters of Ti-6Al-4V titanium alloy using the Response Surface
Methodology, Eksploatacja i Niezawodnosc 24 (2022) 668–676, https://doi.org/10.17531/ein.2022.4.7.
[32] M.A. Khan, S.H.I. Jaffery, M. Khan, M. Younas, S.I. Butt, R. Ahmad, et al., Multi-objective optimization of turning titanium-based alloy Ti-6Al-4V under dry, wet,
and cryogenic conditions using gray relational analysis (GRA), International Journal of AdvaTnced Manufacturing Technology 106 (2020) 3897–3911, https://
doi.org/10.1007/s00170-019-04913-6.
[33] E.M. Gutema, M. Gopal, H.G. Lemu, Minimization of surface roughness and temperature during turning of aluminum 6061 using response surface methodology
and desirability function analysis, Materials 15 (2022), https://doi.org/10.3390/ma15217638.
[34] G. Sutter, G. List, Very high speed cutting of Ti-6Al-4V titanium alloy - change in morphology and mechanism of chip formation, Int J Mach Tools Manuf 66
(2013) 37–43, https://doi.org/10.1016/j.ijmachtools.2012.11.004. C
[35] S. Nes¸eli, S. Yaldiz, E. Türkes¸, Optimization of tool geometry parameters for turning operations based on the response surface methodology, Measurement
(Lond) 44 (2011) 580–587, https://doi.org/10.1016/j.measurement.2010.11.018.
[36] J. Hua, R. Shivpuri, Prediction of chip morphology and segmentation during the machining of titanium alloys, J Mater Process Technol 150 (2004) 124–133,
https://doi.org/10.1016/j.jmatprotec.2004.01.028.
[37] A. Hamdan, A.A.D. Sarhan, M. Hamdi, An optimization method of the machining parameters in high-speed machining of stainless steel using coated carbide tool
for best surface finish, International Journal of AdvancedA Manufacturing Technology 58 (2012) 81–91, https://doi.org/10.1007/s00170-011-3392-5.
[38] Y. Sahin, Comparison of tool life between ceramic and cubic boron nitride (CBN) cutting tools when machining hardened steels, J Mater Process Technol 209
(2009) 3478–3489, https://doi.org/10.1016/j.jmatprotec.2008.08.016.
[39] Z.G. Wang, Y.S. Wong, M. Rahman, High-speed milling of titanium alloys using binderless CBN tools, Int J Mach Tools Manuf 45 (2005) 105–114, https://doi.
org/10.1016/j.ijmachtools.2004.06.021.
[40] S. Swain, R. Kumar, I. Panigrahi, A.K. Sahoo, A. Panda, Machinability performance investigation in CNC turning of Ti–6Al–4V alloy: dry versus iron-aluminium
oil coupled MQL machining comparisonR, International Journal of Lightweight Materials and Manufacture 5 (2022) 496–509, https://doi.org/10.1016/j.
ijlmm.2022.06.002.
[41] R.R. Mishra, R. Kumar, A.K. Sahoo, A. Panda, Machinability behaviour of biocompatible Ti-6Al-4V ELI titanium alloy under flood cooling environment, in:
Mater Today Proc, vol. 23, Elsevier Ltd, 2020, pp. 536–540, https://doi.org/10.1016/j.matpr.2019.05.402.
[42] T.Y. Liu, S. Zhang, Q. Wang, X.H. Min, C. Dong, Composition formulas of Ti alloys derived by interpreting Ti-6Al-4V, Sci China Technol Sci 64 (2021)
1732–1740, https://doi.org/10.1007/s11431-020-1812-9.
[43] A.K. Sahoo, K. Orra, B.C. Routra, Application of response surface methodology on investigating flank wear in machining hardened steel using PVD TiN coated
T
mixed ceramic insert, International Journal of Industrial Engineering Computations 4 (2013) 469–478, https://doi.org/10.5267/j.ijiec.2013.07.001.
[44] Z. Liao, J.M. Schoop, J. Saelzer, B. Bergmann, P.C. Priarone, A. Splettsto¨ßer, et al., Review of current best-practices in machinability evaluation and
understanding for improving machining performance, CIRP J Manuf Sci Technol 50 (2024) 151–184, https://doi.org/10.1016/j.cirpj.2024.02.008.
[45] Kleijnen JPC. RESPONSE SURFACE METHODOLOGY. Response Surface Methodology. (CentER Discussion Paper 2014:2014–27.
[46] M. Sulaiman, Chc, Gj, Km, Optimization of turning parameters for titanium alloy Ti-6Al-4V ELI using the response surface method (RSM), Journal of Advanced
Manufact E uring Technology (JAMT) 7 (2013) 1985–3157.
[47] R. Kumar, A. Kumar Sahooa, K. Satyanarayana, G. Venkateswara Rao, Some studies on cutting force and temperature in machining Ti-6AL-4V alloy using
regression analysis and ANOVA, International Journal of Industrial Engineering Computations 4 (2013) 427–436, https://doi.org/10.5267/j.ijiec.2013.03.002.
R
18