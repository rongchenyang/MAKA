# Analysis of machining deformation for adaptive CNC machining technology of near-net-shaped jet engine blade

*[41] D. Wu, H. Wang, J. Peng, K. Zhang, J. Yu, Y. Li, M. Wang, X. Zhang, IJAMT 104 (2019) 3383-3400*

ChineseJournalofAeronautics,(2020),33(4):1311–1328
Chinese Society of Aeronautics and Astronautics
& Beihang University
Chinese Journal of Aeronautics
cja@buaa.edu.cn
www.sciencedirect.com
Machining fixture for adaptive CNC machining
process of near-net-shaped jet engine blade
Dongbo WUa, Hui WANGa,*, Jinsong PENGa, Kaiyao ZHANGa,b, Jie YUc,
Xuesong ZHENGd, Yunhai CHENd
aState Key Laboratoryof Tribology,Beijing Key Labof Precision/Ultra-Precision Manufacturing Equipment and
Control, Departmentof MechanicalEngineering, TsinghuaUniversity, Beijing 100084,China
bYantaiUniversity, Yantai264005,China
cAECC Xi’anAero-engine LTD,Xi’an710021,China
dBEIJING POLYTECHNIC, Beijing 100176,China
Received 15December 2018; revised23January 2019;accepted 21May2019
Available online10July2019
KEYWORDS Abstract Low stiffness and positioning problems are difficulties and challenges in the precise
machiningofnear-net-shapedblades.Thispaperaimstoachievehighaccuracyinmanufacturing
AdaptiveCNCmachining
process; by fixture- and deformation-control in the adaptive CNC machining process. Adaptive CNC
Clampingforce; machiningtechnologyisfirstanalyzed,andnewfixture-evaluationcriteriaandmethodstoevaluate
Clampingsequence; the adaptive CNC machining process fixture design are built. Second, a machining fixture is
Fixturedisplacement designed and manufactured after analyzing its positioning scheme, clamping scheme, materials
response; (PEEK-GF30), and structure characteristics. Finally, the designed fixture is analyzed by FEA
Machiningfixture; and experimentally verified by a cutting experiment. The results show that the deformation of
Near-net-shapedblade
thebladeisanoverallrigid-bodydisplacement,themaindeformationoftheblade-fixturesystem
occurs on the four clamping heads, and this fixture can effectively protect the blade from local
deformation. The proposed clamping-sequence method reliably and effectively controls the local
maximumdeformationoftheblade.Thesystemstiffnessisincreasedby20Hz,witheachclamping
forceincreasedby200N.Bothhigh-andlow-frequencydisplacementinroughingmillingorfinish-
ingmillingareacceptablerelativetotheaccuracydemandofblademachining.Thisfixtureandan
adaptiveCNCmachiningprocesscanachievehighaccuracyinblademanufacturing.
(cid:1)2019ChineseSocietyofAeronauticsandAstronautics.ProductionandhostingbyElsevierLtd.Thisis
anopenaccessarticleundertheCCBY-NC-NDlicense(http://creativecommons.org/licenses/by-nc-nd/4.0/).
1. Introduction
* Correspondingauthor.
E-mailaddress:wanghuisx@gmail.com(H.WANG). Asoneofthekeycomponentsofanairplaneengine,theblade
PeerreviewunderresponsibilityofEditorialCommitteeofCJA. plays a vital role in its overall performance. The design and
manufacture of blades is a challenging scientific problem due
to their large numbers, complex shapes, high-performance
Production and hosting by Elsevier demands, difficulty in mechanical processing, and propensity
https://doi.org/10.1016/j.cja.2019.06.008
1000-9361(cid:1)2019ChineseSocietyofAeronauticsandAstronautics.ProductionandhostingbyElsevierLtd.
ThisisanopenaccessarticleundertheCCBY-NC-NDlicense(http://creativecommons.org/licenses/by-nc-nd/4.0/).
1312 D.WU etal.
tofailure.1Inaddition,bladesoperateforlongperiodsoftime Theproblemoflowstiffnessissolvedbymulti-pointposi-
under the harsh conditions of high temperatures, pressures, tioning and auxiliary support, which can increase the system
andspeeds.Theseconditionsplacehighrequirementsonblade stiffness and reduce the deformation of thin-walled parts by
materialsandtheprocessesofmachining,heattreatment,and changing their force state. A fixture can directly clamp the
surface spraying.2 As the last step in the blade-forming pro- blade, and an auxiliary support to enhance the stiffness of
cess,machiningplaysavitalroleinthemechanicalproperties the blade-fixture system. However, an auxiliary support is
oftheblade3andiscomplicatedduetothematerialandstruc- not conducive to milling because it interferes with the cutter.
tural characteristics of the blade. Titanium alloy and high- After one side of the tenon root is milled, the blade must be
temperature alloy are the main materials for airplane engine turnedovertomilltheotherside,whichseriouslyimpactscut-
blades due to their high performance and low weight, and ting efficiency and consistency. Our research team11 improves
these materials are typically difficult to machine due to their the auxiliary support scheme based on machine tool-fixture
high cutting temperature and severe process hardening. The linkage. The auxiliary support can avoid the cutter by auto-
blade body portion is a typical thin-walled free-form surface matically expanding and contracting the hydraulic auxiliary
withatinyradiusoftheleadingandtrailingedgesandacom- support block, and it can be automatically locked to avoid
plexandvariableradiusofcurvatureatdifferentpoints.4Wind changing the blade position when subjected to a force of
tunnel experiments were used to design a blade with fluid approximately 5N. The hydraulic system control program
properties. canbeintegratedintothemachinetoolmotion-controlsystem.
Precision forging, as a typical near-net-shaped process,5 is This scheme can avoid secondary clamping and improve effi-
an important development in the manufacture of titanium ciency and consistency. The equipment and process scheme
alloy parts for airplane engines and is especially suitable for have a certain application value and will be displayed at the
blades. Precision-forged blades have better reliability, service 12th China International Machine Tool Show (CIMES2014).
life, and fatigue resistance at high temperatures, high pres- However,thisresearchideaandprocesssolutionareimprove-
sures, and high-speed rotation, and the accuracy of the main ments to the traditional scheme and only increase the system
parts meets the requirements of the blade. However, the con- stiffness;theydonotsystematicallysolvetheproblemofdiffi-
tour accuracy of a precision-forged blade tenon root and tip cult positioning and low stiffness. With the development of
cannot be used directly in airplane engines and must be digital-detection technology and the promotion of detection
CNC-machinedduetothepoorformingaccuracyofprecision precision and speed,12,13 adaptive CNC machining technol-
forgingforsmallradiiandgeometricallycomplexparts.CNC ogy14,15 canbe used in blademanufacturing. The accuracy of
machining is the guarantee of the final quality of the blade. blade positioning will be greatly improved because the blade
Sculpturedsurfacesandthin-walledshapeswillhaveanegative position and shape are measured online after clamping,16
effecton the machining accuracy of the blade tenonroot and and the NC program can compensate for positioning error
tip, and the machining fixture and CNC process will have a and improve positioning accuracy. This technology is becom-
dominant influence on the final machining quality.6 Position- ing indispensable in research and application of advanced
ing is especially difficult in machining the blade tenon root manufacturingtechnology,17,18andtheproblemofpositioning
because the positioning part is only the blade body surface, difficultyissolved.However,deformationproblemscausedby
whichhasacontourerrorof0.08mmafterprecisionforging, lowstiffnessremaintobesolved.Researchonfixtureisneces-
leading to inaccurate positioning. Clamping is also difficult sarytomatchtheadaptiveCNCmachiningprocess,especially
because this blade is a typical thin-walled, free-surface part fixturematerialand structuralproblems.
whose low stiffness cannot bear large cutting and clamping Research on machining fixtures mainly focuses on fixture
forces.7 Therefore, the difficulty of positioning and low stiff- design, clamping-force analysis, and clamping-deformation
ness are the two major problems in CNC-machining a blade control.Fixturescanbedesignedandmanufacturedaccording
tenonroot. tothestructureandmachiningprocessingofaworkpiece.The
At present, the blade is poured by a low-melting-point clampingforcedirectlyaffectsthereliabilityofbladeclamping,
alloy to form a square box, which is used as a positioning clamping deformation, and machining accuracy, and the
reference and clamping body to indirectly clamp the blade. fixture-workpiece system must have appropriate clamping
The alloy is made from bismuth, cadmium, and lead, and force to ensure fully stable contact between the workpiece
its melting point is near 850(cid:3)C.8 This clamping solution and the positioning and clamping parts of the fixture; hence,
solves the problems of positioning and low stiffness and is the analysis of clamping force is an important task in fixture
one of the most commonly used process methods. However, design.There havebeenmanystudies onfixtureoptimization
there are still many defects in the context of intelligent regarding clamping force and deformation. For instance,
manufacturing. For instance, positioning accuracy is reduced Liao19 established a fixture-workpiece model and analyzed
due to positioning benchmark conversion9 caused by a the requirement of clamping factors for stability of the
free-form-surface six-point positioning fixture before pouring machiningprocess.Djordje20studiedthefixturelayout,focus-
and the large positioning error of pouring the square box ing on acquisition positioning and clamping layout schemes.
caused by heat effects.10 The residue of the alloy is not com- Kulanlara21optimizedtheclampinglayoutinthecuttingpro-
pletelyremovedafterprocessingbyanitricacidsolution,and cessbythegeneticalgorithmtominimizethemaximumdefor-
this affects the performance and quality of the blade surface mation. Haiyan22 studied the minimum clamping force that
and reduces its fatigue strength and impact strength.2 This satisfiesdynamicclampingstabilityandestablishedadynamic
process is inefficient and expensive and cannot be automated clampingmodel.Noneofthesemodelsandmethodsissuitable
to a high degree. The offline production method requires the to the adaptive CNC machining process fixture design due to
blade to be removed from the production line and taken to a therequirementofanear-net-shapedblade.First,asatypical
separate workshop for manual pouring. cantilever beam, it is important to balance between firmly
Machining fixturefor adaptiveCNCmachining process 1313
holdingthebladeandavoidingexcessivesurfacedistortionor radius. Therefore, the tenon root, blade tip, and leading and
damage. Second, to evaluate the adaptive CNC machining trailingedgesmust bemachined byCNCprocesstechnology.
process fixture will require new fixture-evaluation criteria Thekeytechnicalmachiningproblemsofthisbladearethe
andmethods. CNC machining of the leading and trailing edges and tenon
Basedontheaboveanalysis,thispaperresearchesmachine root.Leadingandtrailingedgesshouldbemilledfirstbecause
fixtureswiththebackgroundoftheadaptiveCNCmachining twoprocessreferenceblockswithhighaccuracyensuredbythe
process and proposes that reasonable fixture and adaptive precision forging process can be used as positioning bench-
CNCmachiningtechnologycansystematicallysolvetheman- marks. The two process reference blocks, which are specially
ufacturingproblemofajetengineblade.Theremainderofthis designedandprecisionforged,canobtainconsistentposition-
paper is organized as follows. The adaptive CNC machining ing. Sufficient clamping force is necessary for a stable cutting
process is described in Section 2, and new fixture-evaluation processandtoresistcuttingdeformation.Therefore,aspecific
criteria and methods are proposed to evaluate the adaptive fixture should be designed to cut leading and trailing edges.
process.InSection3,amachiningfixtureisdesignedandman- However, the positioning parts, which are two process refer-
ufactured after analyzing its positioning scheme, clamping ence blocks and a clamping part (the tenon root), will cause
scheme, materials (PEEK-GF30), and structural characteris- the blade to shift from the theoretical positioning. More
tics. In Section 4, research conditions and methods are intro- importantly, the arc radius of the leading and trailing edges
duced, including FEA and an experimental platform. isverysmall,theblankshavepoorconsistencyduetothepoor
Simulation and experimental results are analyzed and dis- formingaccuracyoftheprecisionforgingprocessinthesmall
cussedinSection5.First,theoveralldeformationoftheblade circular arc area, and the removal margin is small, which is
and clamping heads are analyzed by FEA.Second, anempir- typical of precision machining. It is necessary to compensate
ical model between clamping forces and maximum deforma- forthepositionshift,andadaptiveCNCmachiningisagood
tion is established by FEA, orthogonal experiments, and choicefortheleadingandtrailingedgesofthistypeofblade.
statistical analysis, and a clamping sequence is determined The high-precision leading and trailing edges after CNC
based on sensitivity and relative sensitivity models. Third, machiningcanbeusedasthepositioningparttomillthetenon
theinfluenceofclampingforcesonfixturestiffnessisanalyzed rootandtip,andtherearetwodegreesoffreedomatthetrail-
by modal testing and FEA. Finally, a cutting experiment is ingorleadingedges.Sixdegreesoffreedomlimittheposition-
conductedtoanalyzethedisplacementresponseundercutting ingoftheblade,whichisaflatstructure.Thepositioningpart
and clamping forces to analyze the verification of the fixture is only the blade body surface to limit the remaining four
and the adaptive CNC machining process. Our results are degrees of freedom. Unfortunately, the blade body surface
summarized anddiscussed in Section6. after precision forging has a surface contour error of
0.08mm,whichwillleadtoinaccuratepositioning.Theclamp-
2.Adaptive CNC machiningprocess of near-net-shaped blade ingpartisalsoonlythebladebodysurface,whosestiffnessis
lowduetotheblade’sthinwall,whosemaximumthicknessis
5mm, and the average thickness is 2mm, so clamping defor-
Fig.1showsatypicalnear-net-shapedbladeformedbypreci-
mation iseasily caused.
sion forging. Its four main parts are the blade body, tenon
Basedontheabovediscussion,errorsincludetheposition-
root,bladetip,andleadingandtrailingedges.Thebladebody
ing error when mill the leading and trailing edge, machining
is the main working surface of the blade. The largest part of
erroroftheleadingandtrailingedge,andbladebodysurface
the blade is made from a typical Ti-6Al-4V titanium alloy. It
errorandclampingdeformationerrorcausedbylowstiffness.
has a complex shape because it is a typical free-form surface
These errors will accumulate in the blade-fixture system,
structure. The formed accuracy of this part is 0.1mm, which
expand from cutting force in the cutting process, and result
fully achievesaccuracy requirements, and itwill need nosub-
in large deformations and poor machining accuracy. More
sequentCNCmachining.Asatypicaladditivemanufacturing
importantly, if the selected fixture material or clamping force
process,precisionforgingisconducivetosavingmaterials,and
is not appropriate, the clamping will be unstable or the blade
thisisaprimaryadvantageofanear-net-shapedblade.How-
willbreak.Therefore,difficultyofpositioningandlowstiffness
ever,itisimpossibletoobtaintherequiredaccuracybypreci-
arethemaintechnicaldifficultiesofCNCmachiningofblades.
sionforgingthetenonrootandbladetip,whichareclamping
AspecialfixturedesignandadaptiveCNCmachiningarerea-
parts. The accuracy requirement of leading and trailing edges
sonable means to solve these problems and achieve high-
is not satisfied due to large curvature changes with a small
precisionmanufacturing.
AdaptiveCNCmachiningtechnologyhastwoparts:online
machine measurement and machining model reconstruction
(seeFig.2).Measurementpointsforonlinemachinemeasure-
ment should be selected based on geometric relationships to
reflect the blade characteristics, and the measurement path
should be planned based on the selected points to obtain the
optimal measurement track. A new CNC machining model
should be reconstructed based on the measurement and theo-
retical models. First, the measuring bad points should be
culledouttoensureusefulmeasurementpointsthatcanreflect
thebladegeometry.Second,themeasurementmodelshouldbe
basedonthemeasurementpoints,andthecorrespondinggeo-
Fig.1 Titaniumalloybladestructure. metricparameters,suchascamberline,chordlength,andradii
1314 D.WU etal.
Fig.2 AdaptiveCNCmachiningprocessandmainfixtures.
ofleadingandtrailingedges,shouldbecalculated.Thecorre- machining process matching. The fixture for adaptive CNC
sponding theoretical model is established based on the design machininggenerallyhasthreeaspects.Oneistheoveralldefor-
model, and its geometric parameters are calculated. Third, mation of the blade and clamping heads, which can be com-
modelregistrationisconductedbasedontheestablishedtheo- pensated for by machining model reconstruction by
reticaland measurement modelsto obtainthe geometric rela- translation and rotation. Another is the maximum deforma-
tionshipbetweenthem. Fourth, the CNCmachining modelis tion of the blade and clamping heads, which is caused by
reconstructed based on the geometric relationship. Finally, improper operation and unreasonable magnitude and
the reconstructed machining model is parameterized and sequence of clamping forces. This local deformation of a cer-
smoothed.BasedonthisadaptiveCNCmachiningtechnology, tain part of the blade affects the accuracy of the registration
the benchmarks, including for measurement, machining, and algorithm and machining model reconstruction. Therefore,
modeling, will become a unified benchmark. The positioning clamping forces should be reasonably optimized to minimize
problemcausedbythepositioningerrorduetopooraccuracy deformationofthebladeandclampingheads.Thirdisstiffness
of the precision forging process is systematically solved and of the blade-fixture system. This occurs because the adaptive
will no longer be considered in fixture design; the fixture will CNC machining process weakens the positioning function
become more targeted and will only be used to firmly clamp andplacesmoreemphasis onthe clampingcapacity.
thebladeandensureastablecuttingprocess.Itwillreducecut- Tosumup,thenewfixture-evaluationcriteriaandmethod
ting deformation and vibration to enable the solution of the foradaptiveCNCmachiningprocessfixturedesignconsistpri-
problem of low stiffness. The key technical issue is how to marily of overall deformation, maximum deformation, and
ensure that the blade is not damaged, based on improving systemstiffness.
the stiffness of the blade-fixture system and the clamping sta-
bilityin the cutting process.
3. Machiningfixturefor theadaptive CNC machining process
Based on the above analysis, it is clear that the difficult
problems and challenges of CNC machining of a near-net-
shaped blade are difficult positioning and low stiffness. The Fixtures for adaptive CNC machining should have specific
problem of positioning difficulty is solved by adaptive CNC structural feature and material characteristics. The fixture
machining algorithms and online measurements, and that of structurehasthreemainparts,asshowninFig.3:1)thefixture
lowstiffness byoptimized design. baseisused as asupport baseand isalways connectedto the
Specifically,inarealadaptiveCNCmachiningprocess,the machine tool; 2) the positioning subassembly provides accu-
NCprogramcancompensateforthepositioningerrorthrough rate positioning to the workpiece; and 3) the clamping sub-
online measurement of workpiece position/shape, which will assembly ensures stability. The clamping subassembly has
leadtothechangeofthedesignandevaluationcriteriaofafix- two independent clamping units, each with one actuator and
ture.Positioningerrorcontrolwillnotbeimportant,whilethe twoclampingheads to pressurethe bladebody.
blade deformation control will be the main problem which Nine positioning (or assistant positioning) heads contact
needs to be considered in fixture design and adaptive CNC the blade body. There are three auxiliary positioning points
Machining fixturefor adaptiveCNCmachining process 1315
4# fix three degrees of freedom of a plane. The accuracy
ofpositionlines2#and8#iscontrolledintheforgingpro-
cessoftheblade,whichiscomplexduetothefree-formsur-
face blade structure and the difficulty of molding TC4
titanium alloy material. The accuracy of precision forging
is approximately 0.1–0.2mm, and the accuracy of those
twopositionlinesislessthan0.1mm.So,themainlocation
points of the blade surface should be distributed on those
twopositionlines (see Fig. 4(a)).
3. Positioningpoint 5#fixesa degreeof freedomof a plane.
4. Positioningpoints6#and7#fixtwodegreesoffreedomof
aplane.Positioningpoints#8and#9areusednottolimit
thedegreeoffreedombuttopreventthebladefromsway-
ing. There isa gapof 1.0mm betweenthe blade andposi-
tioning points8#and9#(see Fig. 4(b)).
Fig.3 Basicstructureoffixture.
Therefore,thereareninepositioningpoints,differentfrom
based on the original six-point positioning of the fixture to the six positioning points for determining a plane. However,
increase the stiffness of the blade-fixture system, which can this is not an over-positioning scheme, as the auxiliary posi-
better clamp the blade and resist deformation caused by cut- tioning points are only used to improve the stiffness of the
ting force, and all these positioning points are based on the blade-fixturesystem.
precision forging process coordinate system (XC, YC, ZC) Theclampingforceisgeneratedbythecompressionadjust-
which is also the coordinate system of the 3D model (see mentscrew,transmittedtotheactivepressureplateviaahinge
Fig. 4(a)). structure, and finally transmitted to the active pressure head
through two independent hinges to the clamp block. This
1. Positioning points1#and2#are in positionline 8#. structure distributes pressure more uniformly, and the pres-
2. Positioningpoints3#and4#,whichareinpositionline2#, suresofthetwoactivepressureheadsareequalwhenignoring
formarotarymotionpairwithonlyonedegreeoffreedom the frictionalforce, as shownin Fig. 5.
that increases system stiffness while avoiding over- Themainstructuralcomponentsofthefixturearemadeof
positioning. Therefore, positioning points 1#, 2#, 3#, and steel, the clamping heads and positioning heads are made of
Fig.4 Positioningschemeoffixture.

## Page 6 text

1316 D.WU etal.
Fig.5 Clampingschemeoffixture.
anddeformation, and the stiffness of the blade-fixture system
Table1 Materialpropertiesofbladeandfixturecomponents.
canbeanalyzedbymodaltestingandFEA.Theanalysisflow
Material Young’smodulus Poissonratio Density is shown in Fig. 6, and the analysis and experimental process
Ti-6Al-4V 110GPa 0.36 4400kg/m3 areas follows.
PEEK-GF30 7GPa 0.38 1510kg/m3 Step1:Calculatetheoveralldeformation,maximumdefor-
STEEL 220GPa 0.30 7800kg/m3 mation,andmodalfrequencyoftheblade-fixturestructureby
FEA based on the ANSYS platform. The numbers of nodes
andelements ofthe blade-fixturesystem arelistedin Table2,
andthematerialparametersoftheblade,clampingheads,and
polyetheretherketone (PEEK-GF30) material, and the blade’s
positioningheadsare shown inTable 1.
mainmaterialis Ti-6Al-4V,as shownin Table 1.
Most important is to emphasize boundary conditions. As
shown in Fig. 7, there are 13 elastic surface contacts between
4. Conditions andmethods
New fixture-evaluation criteria for adaptive CNC machining Table 2 Number of nodes and elements of the blade-fixture
include the overall deformation, maximum deformation, and system.
system stiffness. The overall deformation of the blade and
Components Nodes Elements
clamping heads can be described by deformation and a stress
cloud map obtained by FEA, the maximum deformation can Blade 158762 92284
be described by a mathematical model of the clamping forces
Fig.6 Fixtureanalysisflowchart.

Table 1. Extracted table from page 6.

|  |  |  |
| --- | --- | --- |
|  | Table1 Materialpropertiesofbladeandfixturecomponents. |  |
| Material Young’smodulus Poissonratio Density Ti-6Al-4V 110GPa 0.36 4400kg/m3 PEEK-GF30 7GPa 0.38 1510kg/m3 STEEL 220GPa 0.30 7800kg/m3 |  |  |

Table 2. Extracted table from page 6.

|  |  |  |
| --- | --- | --- |
|  | Table 2 Number of nodes and elements of the blade-fixture system. |  |
| Components Nodes Elements Blade 158762 92284 |  |  |
Machining fixturefor adaptiveCNCmachining process 1317
the blade and fixture components, consisting of positioning current sensor can only obtain the displacement signal of the
pointsandassistantpositioningpoints.Positioningpointssup- observation point in experiments, which can reflect the
port and position the blade, B={L|i=1(cid:1)5}. There are response ability of the fixture under clamping forces and cut-
i
four assistant positioning points on leading and trailing edge tingforces.Thefixtureusedinthisexperimentismanufactured
surface of the blade, C={L|i=6(cid:1)9}, which can restrict byXi’an Aero-Engine(Group)Ltd.
i
thepotentialslipoftheworkpieceunderclampingandcutting Step3:Thestiffnessoftheblade-fixturesystemisanimpor-
forces. At the clamping points of the fixture, A={C| tant indicator to evaluate a fixture for the adaptive CNC
i
i=1(cid:1)4},areclampingpressuresFu,whereF istheclamp- machining process, and it can be expressed by modal fre-
c c c
ing force vector, and u is the direction (to the blade surface) quency.Modalanalysisisnecessary,andthemodalfrequency
c
vector. To illustrate the relation between clamping forces obtainedbyFEAshouldbeverifiedbyexperiments.Therefore,
and deformation, four clamping forces are loaded according modaltestsoftheblade-fixturesystemunderdifferentclamp-
to an orthogonal test, as shown in Fig. 8. Assuming that the ing forces are essential. An acceleration sensor (Dytran
surface of each positioning head on the fixture base is fixed, 3225M23) measures the system’s dynamic response; its sensi-
the displacementsof all pointsonthe surface are U =0. tivity is 49.7mV/g, which ensures a sufficient sampling fre-
xyz
Step2:Testtheclampingforcesanddeformation.Thelab- quency to obtain the displacement response signal. A
oratory equipment includes the following. A thin-film force hammer (Dytran 5850B) with sensitivity 2.5mV/N is used to
sensor measures clamping force; a torque wrench tightens tap the blade-fixture system. A film force sensor measures
the bolt and clamp blade. An eddy current sensor measures clamping forces. The mapping relationship between clamping
therelativedisplacementvariation.Thisnon-contactlinearized forces and modal frequencies of the blade-fixture system is
measurement sensor can measure the distance between the analyzedafterobtainingthemodalfrequenciesunderdifferent
metalconductorandthe probesurfacebystaticanddynamic clamping forces. An LMS data-acquisition system, with eight
non-contact, withhighlinearityand highresolution. data acquisitions (DAQ) module slots for four-channel
The clamping force and deformation test site is shown in dynamic signal inputs, collects the displacement response sig-
Fig.8.Theboltistightenedbyatorquewrench,andclamping nal ofthe blade-fixture system fromthe acceleration sensor.
forcesaresimultaneouslyrecordedbyafilmforcesensor.This ThemodaltestsiteisshowninFig.9.Theboltistightened
process can be adjusted repeatedly until the clamping force by a torque wrench, the clamping forces are simultaneously
takes a specific value. As mentioned above, the positioning recordedbythefilmforcesensor,andthefourclampingforces
heads andclamping heads are made of PEEK-GF30 material (F , F , F , and F ) are adjusted to near 200, 400, 600, 800,
1 2 3 4
with a typical rigid-flexible coupling model, and the eddy 1000N.Modalexperimentsareconductedwitheachclamping
Fig.7 Simplifiedanalysismodelandboundaryconditions.
Fig.8 Clampingforceanddisplacementtestsite.

## Page 8 text

1318 D.WU etal.
Fig.10 Testsiteofcuttingexperimentandapplicationoffixture.
Fig.9 Testsiteofmodaltest.
cutting force data is 25,000Hz, and sample frequency of the
force to obtain the corresponding natural frequencies. Five electricalvortexsensoris1024Hz.Thecuttingforceandrela-
modal frequencies are obtained by FEA with the measured tivedisplacementvariationtestisconductedunderstablecut-
clampingforces.Thesimulationanalysisandexperimentaltest ting conditions, and each group of tests is conducted three
frequencies areanalyzed andsummarized. timesfor consistency.
Step 4: A cutting experiment and fixture application are
used to verify the feasibility of the fixture. During the cutting
5. Results anddiscussion
experiment, an emulsion-cooling vertical machining center
(KIVHi-CENTER H40) isusedtomilltheblade.Thework-
5.1.Analysisofoveralldeformationofbladeandclampingheads
ingtemperatureofthisfour-axismillingmachinetoolis20(cid:3)C.
Thehard-alloyflat-endcutterhasfourteeth,anditsdiameter
Fig.11showsthedeformationofthebladeandeachclamping
is16mm,andthetenonrootcanbemilledtoaplanewithflat-
headobtainedbyFEA,andthecorrespondingstressisshown
nessof0.07mm.AKistlerrotarydynamometermeasuresthe
inFig.12.Theclampingforces(F ,F ,F ,andF )are500Nin
cutterforce.ThisKistlerrotarydynamometercanbemounted 1 2 3 4
thiscase.Itcanbeseenin Fig.11thatdeformationoccursin
ontheshanktotestitsforce.Thecuttingforcemeasuredfrom
thefourpositioning heads,andthe bladeincursdisplacement
the shank can more directly reflect the interaction force
change rather than local deformation. This phenomenon can
between the cutter and blade relative to the Kistler 9255B
be explained by blade stress. Fig. 12 shows that there is no
dynamic piezoelectric dynamometer. This is because Kistler
stressconcentrationintheblade,whosestressisclosetozero,
9255B dynamic piezoelectric dynamometer tests the cutting
and the stress of the PEEK-GF30 clamping heads and posi-
force after transfer process, and this cutting force produces
tioning heads exceeds the blade stress, which indicates that
between the cutter and blade, and then to the fixture, and
thedeformationmainlyoccursattheclampingandpositioning
finally to the test platform. A Kistler 5017A charge amplifier
heads.Themaximumdeformationoftheblade-fixturesystem
and HBM data-acquisition and processing system are used
is 0.0525mm, and the average deformation is around
tocollectcuttingforces.MATLABsoftwareisusedtoprocess
0.028mm.
the cutter-force signals, including filtering and numerical
However, if the clamping and positioning heads are made
calculations.
ofsteel,therewillbeseriouslocaldeformationandstresscon-
The cutting experiment and fixture application proceed as
centration in the blade, especially near the clamping heads.
follows. The blade is clamped according to the proposed
Theclampingheadsshowlessstressthantheblade,indicating
clampingscheme,andtherelativedisplacementvariationdur-
thatthedeformationoccursattheblade.Themaximumdefor-
ing the clamping process is measured by the electrical vortex
mation is 0.0026mm, and the average deformation is around
sensor. Milling experiments, including roughing milling and
0.0017mm, which is far less than the deformation of steel
finishing milling, are conducted. The machining parameters
clamping and positioning heads. Therefore, this positioning
are shown in Table 3. The cutting force is tested by a Kistler
and clamping method can accurately position the blade, but
rotary dynamometer, and the relative displacement variation
itwill badlydamagethe blade throughstress concentration.
is measured by an electrical vortex sensor. The relationship
Itisanobviouscontradictionthattheclampingheadsand
betweencuttingforceanddisplacementisanalyzed.Thesche-
positioning heads are both easy or difficult to deform. If the
matic diagram is shown in Fig. 10. The sample frequency of
clamping and positioning heads are difficult to deform, the
blade will be priority to deform, which will lead to small
defectsontheairfoilsurfaceandaffecttheservicelifeandreli-
ability of final blade, especially for the thin-walled complex
Table3 Mainmachiningparametersfortheblade.
curvedbladeinthecaseofhighclampingpressure.Conversely,
Millingprocess Rotation Feedrate Cutting easilydeformedclampingandpositioningheadsenablebetter
speed depth bladeprotectionandimprovetheservicelifeandreliabilityof
Roughing 800r/min 0.3mmper 5mm thefinalbladebutarebadforaccuratepositioningduetoposi-
milling tooth tioningerrorcausedbythedeformationofpositioningheads.
Finishing 1200r/min 0.2mmper 0.2mm Weprioritizetheprotectionofthebladefromdamage,andthe
milling tooth inaccurate positioning will be compensated by the adaptive

Table 3. Extracted table from page 8.

|  |  |  |
| --- | --- | --- |
|  | Table3 Mainmachiningparametersfortheblade. |  |
| Millingprocess Rotation Feedrate Cutting speed depth Roughing 800r/min 0.3mmper 5mm milling tooth Finishing 1200r/min 0.2mmper 0.2mm milling tooth |  |  |

## Page 9 text

Machining fixturefor adaptiveCNCmachining process 1319
Fig.11 Deformationcloudmapofbladeandeachclampinghead.
Fig.12 Stressofbladeandeachclampinghead.
CNCmachiningtechnology.Therefore,theproblemsofposi-
tioningandlowstiffnesswillbesolvedbydesigningareason- Table4 Leveloffactordistributionofclampingforces.
able fixture and matching suitable adaptive CNC machining
Level A B C D
process.
F(N) F (N) F(N) F(N)
1 2 3 4
5.2.Effect ofclamping forces onmaximumdeformation (cid:3)1 300 300 300 300
0 600 600 600 600
1 900 900 900 900
Four factors and three levels (L3) of orthogonal simulation
4
analysis are designed to analyze the coupling effect of clamp-
ingforcesonthemaximumdeformation.Fourmainclamping
forces affect deformation. These are F (denoted as A), F
1 2
(denoted as B), F (denoted as C), and F (denoted as D). theclampingforcecombinationisdesignedbyacentralcom-
3 4
Thedistributionoftheseforcesonthebladesurfaceisshown positemethod.ThemaximumdeformationisshowninTable5.
in Fig. 8,and the testfactorlevel is shownin Table4. The maximum deformation prediction model is nonlinear,
To research the influence of clamping forces on the maxi- considering that the maximum deformation is influenced by
mumdeformationenablestheunderstandingoftheinteraction the coupling effect of clamping forces rather than a single
rule between clamping forces and maximum deformation. force. Therefore, a quadratic regression design is selected for
Most widely used is the response surface method, whereby thisstudy:

Table 4. Extracted table from page 9.

|  |  |  |
| --- | --- | --- |
|  | Table4 Leveloffactordistributionofclampingforces. |  |
| Level A B C D F(N) F (N) F(N) F(N) 1 2 3 4 (cid:3)1 300 300 300 300 0 600 600 600 600 1 900 900 900 900 |  |  |

## Page 10 text

1320 D.WU etal.
Table5 Orthogonalexperimentaldesignandtestresults. Table6 ANOVAtablefortheregressionmodel.
Run A B C D Maximum Source Sumof DF Mean Fvalue Pvalue
F (N) F(N) F(N) F (N) deformation squares square Prob>F
1 2 3 4
d(mm)
Model 0.03361 14 0.002401 489.09 0.000
1 600 600 600 600 (cid:3)0.20159 A 0.000155 1 0.000155 31.51 0.000
2 600 600 600 600 (cid:3)0.20159 B 0.000009 1 0.000009 11.89 0.000
3 600 900 600 900 (cid:3)0.24222 C 0.000132 1 0.000132 26.96 0.000
4 600 300 600 900 (cid:3)0.24547 D 0.032506 1 0.032506 6622.19 0.000
5 300 600 900 600 (cid:3)0.20121 A2 0.000027 1 0.000027 0.05 0.823
6 900 900 600 600 (cid:3)0.19715 B2 0.000040 1 0.000040 0.05 0.821
7 600 600 900 900 (cid:3)0.23932 C2 0.000105 1 0.000105 0.80 0.389
8 600 600 300 300 (cid:3)0.13625 D2 0.000533 1 0.000533 108.57 0.000
9 300 600 600 300 (cid:3)0.14375 A(cid:4)B 0.000000 1 0.000000 0.01 0.921
10 600 300 900 600 (cid:3)0.19886 A(cid:4)C 0.000000 1 0.000000 0.01 0.921
11 300 600 600 900 (cid:3)0.2472 A(cid:4)D 0.000001 1 0.000001 0.19 0.669
12 900 600 600 300 (cid:3)0.13531 B(cid:4)C 0.000000 1 0.000000 0.06 0.810
13 900 600 900 600 (cid:3)0.1944 B(cid:4)D 0.000013 1 0.000013 2.56 0.136
14 300 300 600 600 (cid:3)0.20726 C(cid:4)D 0.000089 1 0.000089 18.21 0.001
15 600 900 900 600 (cid:3)0.19691 Residual 0.000059 12 0.000005
16 900 300 600 600 (cid:3)0.2 Lackoffit 0.000059 10 0.000006
17 600 300 600 300 (cid:3)0.13789 Pureerror 0.000000 2 0.000000
18 600 900 600 300 (cid:3)0.14173 Total 0.033670 26
19 600 600 300 900 (cid:3)0.24953
20 600 900 300 600 (cid:3)0.20579
21 600 600 900 300 (cid:3)0.14495
22 600 300 300 600 (cid:3)0.20883 The desired confidence level for ANOVA is considered to be
23 900 600 300 600 (cid:3)0.20392 95%.ThemodelFvalueof489.09showsthatthemodelissig-
24 900 600 600 900 (cid:3)0.2407 nificant.TheFtestwithaverylowprobabilityvalue(Pvalue
25 600 600 600 600 (cid:3)0.20159 Prob>F=0.0001) shows a high significance of the regres-
26 300 900 600 600 (cid:3)0.20396 sionmodel,as shownin Table6.
27 300 600 300 600 (cid:3)0.21118 To analyze the coupling effect of clamping forces on the
maximum deformation, the zero-level values of two clamping
Xk Xk Xk forces are substituted in the empirical model, the other two
Y¼d(cid:3)e¼b þ bx þ b xx þ b x2 ð1Þ clampingforcesareusedasthevariables,andtheresponsesur-
0 i i ij i j ii i
i ¼0 i ¼0 i¼0 face of the clamping forces to the maximum deformation can
whereYisthepredictedmaximumdeformation,disthemax- beobtained,as shownin Fig. 13.
imum deformation, e is the error, b is the model coefficients, ItcanbeseeninFig.13(a)thatthemaximumdeformation
andxis the levelof clampingforce. gradually increases as F 1 and F 2 increase, and F 1 has a more
The coefficientmatrix canbecalculated as significanteffectthanF 2 .Fig.13(b)showsthatthemaximum
(cid:2) (cid:3) deformationgraduallyincreasesasF andF increase,andF
b¼ XTX (cid:3)1XTX ð2Þ
hasamoresignificanteffectthanF .I
1
tcanbe
3
seeninFig.13(c
1
)
3
that the maximum deformation gradually increases with F
where X is a matrix composed of the experimental variables, 4
andisalmostunchangedasF increases;F hasamoresignif-
andbis amatrix of theexperimental results. 1 4
icanteffectthanF .Fig.13(d)showsthatthemaximumdefor-
The maximum deformation prediction model for the 1
mationgraduallydecreasesasF andF increase,andF hasa
clampingforcesisestablishedaccordingtoEq.(2).Themulti- 2 3 3
moresignificanteffectthanF .ItcanbeseeninFig.13(e)that
ple regression model between the maximum deformation and 2
themaximumdeformationgraduallydecreasesasF increases
clamping forces is established by converting the experimental 4
andisalmostunchangedasF increases;F hasamoresignif-
parametersandresultsinmatrixformandcombiningtheleast 2 4
icanteffectthanF .Fig.13(f)showsthatthemaximumdefor-
squaresregressionapproach.The finalprediction modelis 2
mation gradually increases as F increases and is almost
4
d¼ (cid:3)0:0562167 þ 1:96167(cid:4)10(cid:3)5F (cid:3)3:35278(cid:4)10(cid:3)5F (cid:3)6:44722(cid:4)10(cid:3)6F (cid:3)3:46872(cid:4)10(cid:3)4F
1 2 3 4
(cid:3)2:43056(cid:4)10(cid:3)9F 2(cid:3)2:47222(cid:4)10(cid:3)9F 2(cid:3)9:52778(cid:4)10(cid:3)9F 2 þ 1:11069(cid:4)10(cid:3)7F 2
1 2 3 4 ð3Þ
(cid:3)1:25000(cid:4)10(cid:3)9F (cid:4)F (cid:3)1:25000(cid:4)10(cid:3)9F (cid:4)F (cid:3)5:38889(cid:4)10(cid:3)9F (cid:4)F
1 2 1 3 1 4
(cid:3)3:02778(cid:4)10(cid:3)9F (cid:4)F þ1:96944(cid:4)10(cid:3)8F (cid:4)F þ 5:25278(cid:4)10(cid:3)8F (cid:4)F
2 3 2 4 3 4
To test the significance of the maximum deformation pre- unchangedasF increases;F hasamoresignificanteffectthan
3 4
diction model, variance (ANOVA) analysis, residual analysis, F .Therefore,themaximumdeformationismostlysensitiveto
3
and comparison of actual and predicted value are conducted. F ,followed byF ,F , andF .
4 1 3 2

Table 5. Extracted table from page 10.

|  |  |  |
| --- | --- | --- |
|  | Table5 Orthogonalexperimentaldesignandtestresults. |  |
| Run A B C D Maximum F (N) F(N) F(N) F (N) deformation 1 2 3 4 d(mm) 1 600 600 600 600 (cid:3)0.20159 2 600 600 600 600 (cid:3)0.20159 3 600 900 600 900 (cid:3)0.24222 4 600 300 600 900 (cid:3)0.24547 5 300 600 900 600 (cid:3)0.20121 6 900 900 600 600 (cid:3)0.19715 7 600 600 900 900 (cid:3)0.23932 8 600 600 300 300 (cid:3)0.13625 9 300 600 600 300 (cid:3)0.14375 10 600 300 900 600 (cid:3)0.19886 11 300 600 600 900 (cid:3)0.2472 12 900 600 600 300 (cid:3)0.13531 13 900 600 900 600 (cid:3)0.1944 14 300 300 600 600 (cid:3)0.20726 15 600 900 900 600 (cid:3)0.19691 16 900 300 600 600 (cid:3)0.2 17 600 300 600 300 (cid:3)0.13789 18 600 900 600 300 (cid:3)0.14173 19 600 600 300 900 (cid:3)0.24953 20 600 900 300 600 (cid:3)0.20579 21 600 600 900 300 (cid:3)0.14495 22 600 300 300 600 (cid:3)0.20883 23 900 600 300 600 (cid:3)0.20392 24 900 600 600 900 (cid:3)0.2407 25 600 600 600 600 (cid:3)0.20159 26 300 900 600 600 (cid:3)0.20396 27 300 600 300 600 (cid:3)0.21118 |  |  |

Table 6. Extracted table from page 10.

|  |  |  |
| --- | --- | --- |
|  | Table6 ANOVAtablefortheregressionmodel. |  |
| Source Sumof DF Mean Fvalue Pvalue squares square Prob>F Model 0.03361 14 0.002401 489.09 0.000 A 0.000155 1 0.000155 31.51 0.000 B 0.000009 1 0.000009 11.89 0.000 C 0.000132 1 0.000132 26.96 0.000 D 0.032506 1 0.032506 6622.19 0.000 A2 0.000027 1 0.000027 0.05 0.823 B2 0.000040 1 0.000040 0.05 0.821 C2 0.000105 1 0.000105 0.80 0.389 D2 0.000533 1 0.000533 108.57 0.000 A(cid:4)B 0.000000 1 0.000000 0.01 0.921 A(cid:4)C 0.000000 1 0.000000 0.01 0.921 A(cid:4)D 0.000001 1 0.000001 0.19 0.669 B(cid:4)C 0.000000 1 0.000000 0.06 0.810 B(cid:4)D 0.000013 1 0.000013 2.56 0.136 C(cid:4)D 0.000089 1 0.000089 18.21 0.001 Residual 0.000059 12 0.000005 Lackoffit 0.000059 10 0.000006 Pureerror 0.000000 2 0.000000 Total 0.033670 26 |  |  |
Machining fixturefor adaptiveCNCmachining process 1321
Fig.13 Contourplotofmaximumdeformation.
5.3.Analysis of empiricalmodel andclamping sequence According to the definition of sensitivity, the sensitivity of
themaximumdeformationtoclampingforcesiscalculatedas
8
f
S
o
e
r
n
c
s
e
i
s
t
.
iv
I
i
t
ty
ca
is
n
th
b
e
e
d
d
e
e
g
te
r
r
e
m
e
i
o
n
f
e
m
d
a
b
x
y
im
th
u
e
m
se
d
n
e
s
f
i
o
ti
r
v
m
it
a
y
ti
v
o
a
n
lu
t
e
o
o
c
f
la
c
m
la
p
m
in
p
g
-
>>>>><
S
SF
d
F
ð
1
2
FÞ
¼
¼
1
4
:
:
5
3
6
5
7
5
2
5
(cid:4)
(cid:4)
1
1
0
0
(cid:3)
(cid:3)
5
6
(cid:3)
(cid:3)
4
4
:
:
8
9
6
4
1
4
1
4
2
4
(cid:4)
(cid:4)
1
1
0
0
(cid:3)
(cid:3)
9
9
F
F
1
ingforces,whicharerecognizedassignificantorinsignificant. dðFÞ 2 ð5Þ
Therefore, the clamping forces can be effectively and accu- >>>>>: SF dð 3 FÞ ¼1:7678(cid:4)10(cid:3)5(cid:3)1:905556(cid:4)10(cid:3)8F 3
ratelycontrolledandcanbeeffectivelyoptimizedbythesensi- SF4 ¼(cid:3)3:1346(cid:4)10(cid:3)4 þ2:22138(cid:4)10(cid:3)7F
dðFÞ 4
tivityanalysis.Iftheobjectivefunctionisf(x),anditsvariables
are x=(x , x , x, ..., x ),then if f(x) is derivable, the sensi- Relativesensitivityreflectsthesensitivitydegreeofthemax-
1 2 i n
tivity canbecalculated as imum deformation to clamping forces. Relative sensitivity is
comparedunder auniform dimensionand isexpressed as
S w ð h x e i r Þ e ¼ f(x @ @ ) fð x i x s i Þ objectivefunction,anditsvariablesisx=(x , ð x 4Þ , S0ðx i Þ¼ (cid:4) (cid:4) (cid:4) (cid:4) (cid:4) D f D ð f x ð x x x i i i Þ i Þ (cid:4) (cid:4) (cid:4) (cid:4) (cid:4) ¼ (cid:4) (cid:4) (cid:4) (cid:4) D D fð x x i i Þ fð x x i i Þ (cid:4) (cid:4) (cid:4) (cid:4) ¼ (cid:4) (cid:4) (cid:4) (cid:4)Sðx i Þ fð x x i i Þ (cid:4) (cid:4) (cid:4) (cid:4) ð6Þ
1 2
x,...,x ).S(x)issensitivityofmaximumdeformationtovari- wheref(x)isobjectivefunction,anditsvariablesisx=(x ,x ,
i n i 1 2
ableof x. x,...,x ).S(x)issensitivityofmaximumdeformationtovari-
i i n i

## Page 12 text

1322 D.WU etal.
a a b b l l e e o o f f x x i , . S0ðx i Þ isrelativesensitivity of cuttingforceto vari- S (cid:5)0F4 300; 900 (cid:6) ¼0:38>S (cid:5)0F1 300; 900 (cid:6)
i
rela
R
ti
e
v
l
e
ati
c
v
h
e
a
s
n
e
g
n
e
sit
r
i
a
v
t
it
io
y is
be
d
t
e
w
fi
e
n
e
e
n
d
t
b
h
y
e
th
o
e
bj
a
e
b
c
s
ti
o
v
l
e
ute
fu
v
n
a
c
l
t
u
i
e
on
of
a
t
n
h
d
e ¼0:037>S0(cid:5)F3
300; 900
(cid:6) ð10Þ
variable: ¼0:014>S0(cid:5)F2 (cid:6) ¼0:0031
(cid:4) (cid:4) 300; 900
(cid:4) (cid:4)
(cid:4) F (cid:4)
S0 d F ð 1 FÞ ¼(cid:4) (cid:4) SF dð 1 FÞ fðF ;F (cid:3) ; 1 F (cid:3) ;F (cid:3) Þ (cid:4) (cid:4) ð7Þ Therefore,themaximumdeformationismostlysensitiveto
1 2 3 4 F ,followedbyF ,F ,andF ,andthisresultisconsistentwith
4 1 3 2
The finalrelative sensitivity is theresultsoftheresponsesurfaceanalysisinFig.13.InFig.14
8 >>>>>>>>>>>< S
S
0 d
0
F
F
ð 1
2
FÞ ¼
¼
(cid:4) (cid:4) (cid:4)
(cid:4)
(cid:4)
(cid:4)
(cid:3)2:4 (cid:3)
(cid:3)
30 4
4
:
:
5 8
9
6 6
4
(cid:4) 1
4
1 1
4
0 2
4
(cid:4)
(cid:4)
(cid:3)9 1
1
F 0
0
1 (cid:3)
(cid:3)
2 9
9
þ F
F
1 1
2
: 2
2
5 þ
þ
67 1
4
:
:
2 5
3
(cid:4) 6
5
7
5
1 2
5
0(cid:3) (cid:4)
(cid:4)
5 1
1
F 0
0
1 (cid:3)
(cid:3)
(cid:3) 5
6
F
F
0: 1
2
1925 (cid:4) (cid:4) (cid:4)
(cid:4)
(cid:4)
(cid:4)
w
I
i
(
n
a
n
i ) t
t
,
F
h
h
t
i
e
h F
g
e
i
.
1
n
, s
1
t
e a
e
4
n n
r
(
s
v
b
d i
a
)
t
–
i t
l
v h
(
[
i
d
3
i t s
0
)
y
,
0
v o
t
,
a
h
f l
6
u
e
t
0
h e
0
s
e
]
e
i
,
n m
n
s
s
t
o
a
i
h
t
x
i
t
e
v
i
h
m
i
i
e
t
n u
y
s
t m e
t
o
a
rv
f
b
d a
l
m
e
e
l f
a
o [
r
6
a
x
r 0
n
m
im
0
g
a ,
e
u
t 9 i
m
o
o 0
f
0 n
d
F
] t
e
1
i o s
f
i
o
F
s
h
r
1 i
[
m
g
3
i h
0
n
a
0
e c
t
r
i
,
r
o
e
6
t
n
a h
0
s a
0
t
e
o
n
]
s
.
dðFÞ
(cid:4)
(cid:3)2:47222(cid:4)10(cid:3)9F2 2þ4:3555(cid:4)10(cid:3)6F2 (cid:3)0:2058
(cid:4) ð8Þ F 2 , F 3 , and F 4 first increases and then decreases with the
>>>>>>>>>>>: S
S
0
d
F
0
ð
F
3
F
4
Þ
¼
¼
(cid:4) (cid:4)
(cid:4)
(cid:4)
(cid:4)
(cid:3)9:
(cid:3)
52
2
1
7
:
:
2
7
9
2
8
0
1
(cid:4)
5
3
5
1
8
5
0
(cid:4)
6
(cid:3)
(cid:4)
1
9
0
1
F
(cid:3)
0
3
7
(cid:3)
2
F
8
þ
4
F
1
2
3
:
(cid:3)
7
2þ
6
3
7
:
1
1
8
:
3
(cid:4)
7
4
6
1
6
7
0
(cid:4)
8
(cid:3)
(cid:4)
1
5
0
1
F
(cid:3)
0
3
4
(cid:3)
(cid:3)
F
5
0
4
F
:2
3
113
(cid:4)
(cid:4)
(cid:4)
(cid:4) (cid:4)
6
o
in
0
f
c
0
F
r
]
e
2
i
a
,
s
s
F
h
e
3
i
o
g
,
h
f
a
e
n
F
r
d
2
t
,
h
F
F
a
4
3
n
,
is
i
a
n
[
n
6
t
d
0
h
0
e
F
,
i
4
n
9
,
0
t
a
e
0
n
r
]
v
.
d
a
t
l
h
[6
is
00
v
,
a
9
lu
0
e
0]
i
,
n
so
th
t
e
he
in
s
t
t
e
a
r
b
v
l
a
e
l
r
[
a
3
n
0
g
0
e
,
dðFÞ 1:11029(cid:4)10(cid:3)7F4 2(cid:3)3:1346(cid:4)10(cid:3)4F4 (cid:3)0:0712 Based on this, an alternating clamping method should be
used, and this process is divided into two stages. First is to
To determine the sensitivity order of the maximum defor-
adjust the four clamping forces to be within a range around
mation to the four clamping forces, the average value of the
the target value, and second is to control clamping forces so
relativesensitivityofthewholeintervalisobtainedbythemed-
ian integral value of the relative sensitivity function, which is
calculatedas
Z
Table7 Stablerangeandclampingsequence.
S0xi ¼
1 Mb
S0ðxÞdx ð9Þ
½Mb ;Ma (cid:5) M
b
(cid:3)M
a Ma
i i Parameters Stablerange Firststage Secondstage
F (N) [300,600] ½600(cid:3)d;600(cid:5) Third
whereM andM are,respectively,thelowerandupperlimits 1
a b F (N) [600,900] ½600;600þd(cid:5) First
of the interval, with respective values of 300N and 900N in F 2 (N) [600,900] ½600;600þd(cid:5) Second
3
this case. S0ðx i Þ is the average value of the relative response F 4 (N) [600,900] ½600;600þd(cid:5) Fourth
S0ðxÞin the interval of [M , M ],andis calculatedas:
i a b
Fig.14 Sensitivityofmaximumdeformationonclampingforces.

Table 7. Extracted table from page 12.

|  |  |  |
| --- | --- | --- |
|  | Table7 Stablerangeandclampingsequence. |  |
| Parameters Stablerange Firststage Secondstage F (N) [300,600] ½600(cid:3)d;600(cid:5) Third 1 F (N) [600,900] ½600;600þd(cid:5) First 2 F (N) [600,900] ½600;600þd(cid:5) Second 3 F (N) [600,900] ½600;600þd(cid:5) Fourth 4 |  |  |
Machining fixturefor adaptiveCNCmachining process 1323
as to strictly equal the target value. For example, assume the small clampingforce. F , F and F should bein the rangeof
2 3 4
targetvalueis600N.Inthefirststage,asaroughingclamping ½600;600þd(cid:5).Inthesecondstage,asapreciseclampingstage,
stage,eachclampingforceshouldbeadjustedwithinitsstable F andF arenotsensitiveandshouldbeaprioritytotighten,
3 2
range. F should be in the range ½600(cid:3)d;600(cid:5), whered is a and then F , and finally F . F and F should be strictly con-
1 1 4 1 4
Fig.15 Resultofmodalfrequency.
1324 D.WU etal.
Fig.16 Displacementchangeduringtheclampingprocess.
Fig.17 Testresultsofcuttingforceintheroughingmillingprocess.
trolledandadjustedslowly.Theclampingsequenceandstable natural frequency obtained by the modal test is 805Hz.
rangeare shownin Table7. Fig. 15(b) shows that the first-order natural frequency
obtainedbyFEAis794.5Hz,whichislessthanthemeasured
5.4. Effect ofclamping forceonfixture stiffness naturalfrequency;however,theerrorbetweenFEAandexper-
imentislessthan5%.Therefore,FEMcanreasonablyreflect
Fig. 15(a) shows the modal frequency of the blade-fixture the dynamic characteristic of this fixture-blade system. The
first-order natural frequency when clamping forces are near
system obtained by FEA and experiment when the clamping
400N is 840Hz (see Fig. 15(c) and (d)), when the clamping
forces are near 200N. Fig. 15(a) shows that the first-order
Machining fixturefor adaptiveCNCmachining process 1325
forces are near 600N is 860Hz (see Fig. 15(e) and (f)) when F shouldbeadjustedintherangeof½600;600þd(cid:5),andthe
3
the clamping forces are near 800N is 870Hz (see Fig. 15(i) displacementis lessthan inStep 1.
and (g)), and when the clamping forces are near 1000N is F shouldbeadjustedintherangeof½600(cid:3)d;600(cid:5),andthe
1
910Hz(seeFig.15(i)and(j)).Stiffnessoftheblade-fixturesys- displacementis lessthan inStep 2.
tem will increase by 20Hz when each clamping force is F shouldbeadjustedintherangeof½600;600þd(cid:5),andthe
4
increased by 200N. Therefore, system stiffness can be displacementis lessthan inStep 3.
enhanced by adjusting clamping forces in actual blade Finelyadjust the fourclampingforces to the targetvalue.
production.
In practice, the two forces are best adjusted at the same
5.5.Cutting experiment andapplicationof fixture timetomaintainbalanceandreducedistortion.Inthisexper-
iment, the displacement signal of the observation point
obtained by the eddy current sensor can reflect the response
The alternating clamping method can decrease the maximum
ability of the fixture under the clamping and cutting forces.
deformation and securely clamp the blade. The first stage is
BothF andF areadjustedatthesametimetotheappropri-
toadjustthefourclampingforcestobewithinarangearound 2 3
aterange,asshownabove,thecorrespondingclampingforces
the target value, and the second is to control the clamping
can be obtained by a film force sensor, and the displacement
force to strictly equal the target value, which is 600N in this
signal is recorded by an eddy current sensor. Both F and F
case. In the first stage, as a roughing clamping stage, each 1 4
are then adjusted at the same time to the appropriate range,
clamping force should be adjusted within its stable range.
andtheclampingforcesanddisplacementsignalarerecorded
Specifically:
similarly.Finally,thefourclampingforcesarefinelyadjusted
F shouldbeadjustedintherangeof½600;600þd(cid:5),whered tothetargetvalues.ThetestresultsareshowninFig.16.The
2
displacementof0.08mminthefirststep(adjustingF andF )
is a small amount of clamping force. The maximum dis- 2 3
islargerthaninthesecondstep(adjustingF andF ),whichis
placement should occur in this process because the maxi- 1 4
0.03mm. The displacement in the step of fine adjustment is
mum deformation is mostly sensitive to F , followed by
4
0.01mm, which is very small relative to the first and second
F ,F andF , andthe stable rangeof F is[600, 900].
1 3 2 2
Fig.18 Testresultsofdisplacementintheroughingmillingprocess.
1326 D.WU etal.
Fig.19 Testresultsofcuttingforceinthefinishingmillingprocess.
steps. Therefore, the above clamping method can effectively filtered.Fig.18(c)showstheFFTsignalofdisplacementafter
controlthe deformationof the blade. high-frequencyfiltration.Signalswithafrequencygreaterthan
Toverifythefeasibilityofthefixtureandfurtherapplyitto 50Hz are filtered out because the main frequency of the cut-
the cutting process of the blade, a milling experiment on the ting force is less than 50Hz. Fig. 18(d) shows the time-
blade is conducted, and the cutting force and displacement domain signal in one cycle after filtering, which corresponds
aremeasured,includingroughingmillingandfinishingmilling. to the cutting force. Fig. 18(e) shows the low-frequency dis-
Themainmachining parameters are shownin Table 3. placement signal and cutting rebound in the roughing milling
Fig. 17 shows the test results of cutting force in roughing process.Thedisplacementsignalwiththecuttingprocesstime
milling,andFig.18showsthecorrespondingdisplacementsig- canbeconsideredalow-frequencyblade-deformationsignalat
nalunder thesameprocessparameters. Toanalyzethe corre- three stages: before cutting, during cutting, and springback
spondence between the cutting force and displacement and after cutting; the trend over time can reflect the deformation
evaluate the responsiveness of the fixture under cutting force, oftheblade.Theroughingmillingcurveisadisplacementsig-
FFTisusedtoanalyzethecuttingforceandcuttingdisplace- nalintheentireroughingmillingprocess,thex-axisrepresents
ment signals. Fig. 18(a) shows the domain signal of cutting thenumberofpointscollectedintheroughingmillingprocess,
forceinacycle.Aneddycurrentsensorwithhighsamplingfre- and the y-axis represents the displacement value obtained
quencyandhighresolutionisusedbecausethedisplacementin through smoothing the collection points of the entire curve
cutting is at the level of 0.001mm, there is high-frequency to observe its entire trend. The finishing curve is similarly
noiseinthecuttingdisplacementsignalduetothecomplexity obtained.
ofthecuttingenvironmentandtheinterferenceofotherequip- Intheroughingmillingstage,theresultantcuttingforcesin
ment,andthereisanelectricalsurgevoltagesignalthatshould thex-,y-,andz-directionareintherangeof0–300N,itsRMS
be removed. Therefore, FFT analysis and filtering are value is 132N, and the main cutting frequencies are 13.3Hz,
required. Fig. 18(a) shows the displacement signal measured 26.6Hz, 39.9Hz, and 53.3Hz. The displacement response of
by an eddy current sensor. Fig. 18(b) shows the FFT signal this blade-fixture rigid-flexible coupling system under the
ofdisplacement.Thedisplacementsignalisfilteredtoempha- actionofthesecuttingforcesisshowninFig.18.Itcanbeseen
sizetheresponsesignalofthemaincuttingforce,andonlythe thatthemainfrequenciesofthecutting-forceanddisplacement
displacementsignalwhosemainfrequencycorrespondstothe signalsarealmostthesame,andtheresponse-displacementsig-
cuttingforceislefttoanalyzetheresponseofthecuttingforce nalisasuperpositionofthevibration-displacementsignaland
under a specific fixture, and other displacement signals are deformation signal of the blade, which is composed of elastic

## Page 17 text

Machining fixturefor adaptiveCNCmachining process 1327
Fig.20 Testresultsofdisplacementinthefinishingmillingprocess.
and rigid displacements. A signal with the same cutting-force seen that the main frequencies of the cutting-force and dis-
frequency can be understood to be a high-frequency signal, placementsignalsarealmostidentical.Thecuttingforcecycle
which can be considered a dynamic response signal caused is 0.05s, which is closely related to the cutting spindle speed
by the cutting force. The displacement signal with time can (1200r/min). In the finishing milling stage, a cutting force of
beconsidered a low-frequencyblade-deformation signal,with RMS of approximately 35N with a period of 0.05s in this
the three stages of before cutting, during cutting, and spring- rigid-flexible coupling system of the fixture blade produces a
back after cutting, and the trend with time can reflect the displacement response of 0.0012mm with a period of 0.05s.
deformation of the blade, as shown in Fig. 18(e). The cutting The maximum displacement is 0.006mm in the finishing pro-
force cycle is 0.075s, which is closely related to the cutting cess before,during,and aftercutting (seeFig. 20(e)).
spindlespeed(800r/min).Intheroughingmillingstage,acut- Allofthosedisplacements,asshowninTable8,areaccept-
ting force of RMS of approximately 132N with a period of able for machining accuracy requirements of 0.1mm. This
0.075s in this rigid-flexible coupling system of fixture blade showsthatareasonablefixtureandadaptiveCNCmachining
produces a displacement response whose displacement is process can enable high-accuracy manufacturing of near-net-
0.012mm, with a period of 0.075s. The maximum deforma- shaped blades. This also indicates that the proposed fixture
tion of blade is 0.009mm during the before cutting, cutting is reasonable and can be used in a blade-adaptive CNC
process,andaftercutting.Thismeansthatthe maximumdis- machining process, and the fixture of rigid-flexible coupling
placement during the cutting process is 0.009mm, this dis- is reasonable in protecting the blade from damage with small
placement will rebound when cutting is completed, and it is deformation during the cutting process. The fixture and pro-
an elastic displacement in this rigid-flexible coupling system
dueto the softcharacteristic of PEEK-GF30.
In the finishing milling stage, as seen in Fig. 19, the resul-
tant cutting forces in the x-, y-, and z-directions are in the Table8 Measuringdisplacementvalue.
range of 0–70N, their RMS value is 35N, and the main cut- Process High-frequency Low-frequency
ting frequencies are 20Hz, 40Hz, 60Hz, and 80Hz. There- displacement displacement
fore, the displacement signals whose frequencies are in the
Roughing 0.012mm 0.009mm
ranges [0–19Hz], [21–39Hz], [41–59Hz], [61–79Hz], and [81
Finishing 0.0012mm 0.006mm
to +1 Hz] are filtered out, as shown in Fig. 20(c). It can be

Table 8. Extracted table from page 17.

|  |  |  |
| --- | --- | --- |
|  | Table8 Measuringdisplacementvalue. |  |
| Process High-frequency Low-frequency displacement displacement Roughing 0.012mm 0.009mm Finishing 0.0012mm 0.006mm |  |  |
1328 D.WU etal.
cessing methods described in this paper can provide a basis References
researchandengineeringapplicationforhigh-precisionmanu-
facturing ofnear-net-shaped thin-walled blades. 1. LinXJ,WuDB,YangBY,etal.Researchonthemechanismof
millingsurfacewavinessformationinthin-walledblades.IntJAdv
6. Conclusions ManufTechnol2017;93:2459–70.
2. WangH,WuBH,LiXQ.dvancedmachiningtechnologyofnew
generationcommercialaeroengineblade.AeronautManufTechnol
Inthisstudy,themachiningfixture,clampingforce,clamping 2014;20:26–31[Chinese].
deformation,andcuttingdisplacementresponseinanadaptive 3. LinXJ,WuDB,ShanXF,etal.StudyonflexibleCNCpolishing
CNCmachiningprocessofnear-net-shapedthin-walledblades processandsurfaceintegrityofblade.JMechSciTechnol2018;32
were investigated by theoretical analysis, FEA, and engineer- (6):2735–46.
ing experiments. The resultscanbe summarizedas follows. 4. LinXJ,WangWH,ShanCW.Researchonthenewmanufactur-
ingprocessofaeroengineblade.AeronautManufTechnol2009;45
(05):262–74[Chinese].
1) The new fixture-evaluation criteria and method for an
5. MariniD,CunninghamD,CorneyJR.Nearnetshapemanufac-
adaptiveCNCmachiningprocessmainlyincludeoverall
turingofmetal:areviewofapproachesandtheirevolutions.Proc
deformation, maximum deformation, and system
InstMechEngB-JEng2018;232(4):650–69.
stiffness.
6. Katz R, Srivatsan V, Patil L. Closed-loop machining cell for
2) Theintroduction ofPEEK-GF30 materialanda multi- turbineblades.IntJAdvManufTechol2011;55(9):869–81.
pointsupportstructureisameaningfulattempttoman- 7. Zhang Z, Zhang D, Luo M, Wu B. Research of machining
ufactureabladefixture,leadingtothebladetenonroot vibrationrestraintmethodforcompressorblade.ProcediaCIRP
incurring0.028mm rigid deformation. Themaindefor- 2016;56:133–6.
mation of the blade-fixture system occurs on the four 8. RenJ,FengY,MiX,XuY.AdaptiveCNCmachiningtechnology
clamping heads, and this fixture can effectively protect for precision forging blades of aeroengines. Aeronaut Manuf
Technol2015;22,52-5+9[Chinese].
theblade from localdeformation.
9. Li Z, Jin Z. Application of reference conversion and angle drift
3) Therelationshipbetweentheclampingforces(F ,F ,F ,
1 2 3 error compensation in parts processing. Aerospace Technol
andF )andmaximumdeformationisanalyzedbyFEA
4 1997;01,47–48+35.
and orthogonal experiments, and the empirical model
10. Wang Y, Chen X, Gindy N. Surface error decomposition for
betweentheclampingforcesandmaximumdeformation fixturedevelopment.IntJAdvManufTechnol2007;31(9):948–56.
is established. A reasonable clamping sequence is 11. Wang H, Zhou MX, Yu J, Wang W, Huang B, Rong YM.
obtained to minimize the maximum deformation. The Numerical modeling and analysis of positioning error in aero-
maximum deformation is mostly sensitive to F , fol- engine blade conformal machining. Comput Integr Manuf Syst
4
lowed by F , F , and F ; the corresponding clamping 2016;22(9):2118–26[Chinese].
1 3 2
sequence is F , F , F , and F ; and F and F must be 12. LiYD,GuPH.Free-formsurfaceinspectiontechniquesstateof
2 3 1 4 4 1
theartreview.ComputAidedDesign2004;36(13):1395–417.
precisely controlled. The clamping experiment shows
13. XiongZH,WangMY,LiZX.Acomputer-aidedprobingstrategy
that the proposed method to determine the clamping
for workpiece localization. IEEE Int Conf Robot Autom 2003;3
sequencebysensitivityandrelativesensitivityisfeasible
(1):3941–6.
and can be used to instruct workers to complete the
14. LinXJ,ChenY,WangZW,GuoY,GaoY,ZhangXG.Front
clampingwork in practice. andrearedgemodelreconstructionofprecisionforgedbladesfor
4) The stiffness of the blade-fixture system increases by adaptive machining. Chin J Aeronaut 2015;36(05):1695–703
20Hz when the clamping forces increase by 200N, [Chinese].
and the increase of clamping forces has little effect on 15. ZhangD,ZhangY,WuB,LiS,ZhangS.Applicationofadaptive
thestiffness of this soft-rigid couplingsystem. processing technology in blisk manufacturing. Aeronaut Manuf
5) Thecuttingexperimentshowsthatthefixturedescribed Technol2008;13:51–5[Chinese].
16. GaoJ,ChenX,YilmazO,GindyN.Anintegratedadaptiverepair
inthispapercanbeusedintheadaptiveCNCmachin-
solution for complex aerospace components through geometry
ing process of near-net-shaped thin-walled blades, both
reconstruction.IntJAdvManufTechnol2008;36(11):1170–9.
high- and low-frequency displacement in roughing
17. ElMaraghy H, Barari A, Knopf GK. Integrated inspection and
millingandfinishingmillingareacceptable,andthisfix-
machiningformaximumconformancetodesigntolerances.CIRP
ture and adaptive CNC machining technology have a AnnManufTechnol2004;53(1):411–6.
strong application value in processing near-net-shaped 18. LaineM,JohnT,DraganD,YangXQ.Qualityandinspectionof
thin-walledblades. machininginperations: CMM integration to the machine tool. J
MechSciTechnol2009;131(5):051006–51013.
19. Liao YJ, Hu SJ. Flexible multibody dynamics based fixture-
workpieceanalysismodelforfixturingstability.IntJMachTools
Acknowledgements
Manuf2000;40:343–62.
20. DjordjeV,UrosZ,JankoH.Complexsystemforfixtureselection,
Theauthorwouldliketoacknowledgethesupportandcon-
modification, and design. Int J Adv Manuf Technol 2009;45
tributions of our colleagues in Xi’an Aero-Engine (Group)
(7):731–48.
Ltd. This research is supportedin part by Xi’an Aero-Engine 21. Kulankara K, Shreyes N. Melkote K. Machining fixture layout
(Group) Ltd., National Key Scientific Instrument and Equip- optimizationusingthegeneticalgorithm.IntJMachToolsManuf
mentDevelopmentProject(2016YFF0101900),NationalNat- 2000;40(4):579–98.
ural Science Foundation of China (Grant 51575310) and 22. Haiyan D, Melkote Shreyes N. Determination of minimum
Beijing Municipal Natural Science Foundation (Grant Clampingforcefordynamicallystablefixturing.IntJMachTools
3162014). Manuf2006;46(7–8):847–85.