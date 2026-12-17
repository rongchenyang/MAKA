# Sustainable green cutting fluid for interpreting optimization of process variables while machining on various CNC manufacturing systems

*[40] D. V. P. Ramena, K. A. Vikram, R. Chebolu, P. Barmavatu, V. S. Sikarwar, J. Giri, T. Sathish, IJAMT 136 (2025) 329-342*

The International Journal of Advanced Manufacturing Technology (2021) 117:539–553
https://doi.org/10.1007/s00170-021-07623-0
ORIGINALARTICLE
Optimisation of cutting fluid concentration and operating
– –
parameters based on RSM for turning Ti 6Al 4V
SalahGariani1 &MahmoudAhmedEl-Sayed2 &IslamShyha3,4,5
Received:26March2021/Accepted:29June2021/ Published online: 30 July 2021
#TheAuthor(s)2021
Abstract
Thepaperdetailsexperimentalandoptimisationresultsfortheeffectofcuttingfluidconcentrationandoperatingparameterson
theaveragesurfaceroughness(Ra)andtoolflankwear(V )whenfloodedturningofTi-6Al-4Vusingwater-misciblevegetable
B
oil-basedcuttingfluid.Cuttingfluidconcentration,cuttingspeed,feedrate,andcuttingtoolwerethecontrolvariables.Response
surfacemethodology(RSM)wasemployedtodevelopanexperimentaldesignandoptimiseRaandV usinglinearmodels.The
B
studyrevealedthatcuttingfluidconcentrationhasalittleinfluenceonRaandV performance,whileRawasstronglyaffectedby
B
feedrateandcuttingtooltype.ThedevelopedempiricalmodelalsosuggestedthatthebestparameterssettingtominimiseRaand
V are5%,58m/minand0.1mm/revforcuttingfluidconcentration,cuttingspeed,andfeedrate,respectively,usingH13Atool.
B
Atthissetting,thepredictedsurfaceroughnessandtoolwearwere0.48and30μm,respectively.Inthesamevein,toollifeand
micro-hardness tests were performed at the suggested optimum cutting condition with different cutting speeds. A notable
decreaseintoollife(82.3%)wasobtainedwhenahighercuttingspeedwasused.
Keywords Cuttingfluidconcentration .Vegetableoil-basedcuttingfluid .Ti-6Al-4V .RSM .Optimisation
1 Introduction
conductivities,highdynamicshearstrengthandhighhardness
(e.g. up to360 HV for Ti-6Al-4V), and highchemicalreac-
Cuttingtitaniumismoredemandingthanothermaterialssuch tivityatelevatedtemperatures[1,2].Lowthermalconductiv-
as steel and stainless steel. Titanium-based alloys offer high ity(e.g.7.3W/m·KforannealedTi-6Al-4V)causesaccumu-
strength-to-weight ratios (i.e. 40% lighter than steel alloys), lationofgeneratedheatonthetooltipresultinginlowsurface
high strength, high operating temperatures and exceedingly qualityandhightoolingcosts.Therelativelylowelasticmod-
corrosion resistance, making them desirable materials to use ulusoftitaniumalloys(114GPa)allowsdeflectionofslender
mainlyinaerospaceapplications.However,thesameproper- partsunderhighcuttingforce,promotingchatterandgeome-
ties that give the alloys superior qualities also make them tryproblems.Additionally,intheabsenceofcoolants,titani-
notoriously difficult to cut, owing to their low thermal umalloysmayhaveagreattendencytoreactwithcuttingtool
materialsinanatmosphericenvironment,negativelyaffecting
themechanicalproperties[3,4].Thus,cuttingfluids(CFs)are
* IslamShyha
crucial whenmachining titaniumalloys. They are appliedto
i.shyha@napier.ac.uk
the machining zone to minimise tool wear, improve surface
1 LibyanAuthorityforScientificResearch,Tripoli,Libya finishandincreasetoollife[5].Typically,mineraloil-based,
synthetic,and semi-syntheticcoolantsare the mostcommon
2 DepartmentofIndustrialandManagementEngineering,Arab
fluidsusedinshopfloorsdue totheir chemicalstability and
AcademyforScience,TechnologyandMaritimeTransportAbuQir,
Alexandria,Egypt reuse.However,theuseofsuchfluidspresentshazardstothe
3 FacultyofEngineeringandEnvironment,NorthumbriaUniversity, environment and the operator (e.g. skin and respiratory sys-
NewcastleuponTyneNE18ST,UK temsdiseases)duetothehighamountsofhydrocarbonsexis-
4 SchoolofEngineeringandtheBuiltEnvironment,EdinburghNapier
tentinthesefluids[6–8].Recently,moreattentionwasgiven
University,EdinburghEH105DT,UK
tobiodegradablefluids[9–12].Theincreaseinglobalecolog-
5 DepartmentofProductionEngineering,FacultyofEngineering, icalconsciousnessandthenichemarketofbiodegradablelu-
AlexandriaUniversity,Alexandria21544,Egypt
bricants(7–10%inUSmarkets)allowedecologicalfriendly
540 Int J Adv Manuf Technol (2021) 117:539–553
lubricantsincludingvegetableoil(VO)-basedfluidstoreplace hasbeenfoundasthemostecologicalcuttingconditionnextto
conventionalcuttingfluidcounterpartsinmachiningindustry dry machining, while flood coolant has 94–99% of a total
[9,13].BiodegradabilitywithahighdegradationrateofVO- impactconsideringallcuttingconditions.Inanotherworkby
based cutting fluids is one of the main virtues over conven- Gaurav et al. [22], the VO-based fluid (jojoba oil) was
tionalcuttingfluids[14,15]. benchmarked againstmineral oil-based fluid (LRT 30) when
Additionally, an adequate understanding of cutting fluid MQLturningofTi–6Al–4Valloy.Thecuttingperformancein
supply methods and techniques in machining operations is terms of tool wear, cutting force, and surface finish was
vitalifthequantitiesofthesuppliedmetalworkingfluidsare assessed under five cooling strategies, namely, dry turning,
tobecontrolled. As a such, several cuttingfluid supplysys- MQL LRT 30, nanofluids MQL (VO + nMoS2), and MQL
temshavebeendevelopedtoreducecuttingfluiduse,suchas (VO+nMoS2)coolingtechniqueswereusedtoevaluatecut-
minimum quantity lubricant (MQL), oil mist, and cryogenic ting performance indicators such as tool wear, cutting force,
and gaseous cooling [16]. Gupta et al. [17] compared the and surface finish. The latter was evaluated under different
performanceofthreecoolingstrategiesincludingdry,mono- concentrationsofnanoparticles(0.1,0.5,and0.9%byweight).
jet and dual-jet of cryogenic liquid nitrogen (LN ) during TheMQLturningwithVO+nMoS2(0.1%concentration)is
2
turning Ti-6Al-4V at different cutting speeds ranging from foundtohaveareductionincuttingforce,surfaceroughness,
80to140m/min.Theminimumspecificenergyconsumption, and tool wear in the range of 35 −47% compared to MQL
temperature,andsurfaceroughnesswereobtainedwhencryo- mineraloil-basedfluid(LRT30).Choudhuryetal.[23]exam-
genic LN dual-jet cooling was used. Traditional MQL inedtheperformanceofformulatedVO-basedoilusingMQL
2
coolingmethodwasevaluatedagainstupgradedvortextube- and conventional mineral-based cutting fluids under flood
assisted MQL (VMQL) when turning grade 2 pure titanium cooling when turning of AISI 431 stainless steel. The study
alloywithdifferentevolutionarytechniquesincludingbacteria wasconductedunderidenticalcuttingconditions.Theresults
foraging,particleswarm,andteachinglearning-basedoptimi- showedthattheformulatedvegetable-basedcuttingfluidwas
sationstechniquesabbreviatedasBFO,PSO,andTLBO,re- abletooutperformthemineralbasedfluidby31%intermsof
spectively. The research highlighted that VMQL technique surface finish. Additionally, the tested formulated VO-based
improvedsurfacequalitybynearly15%whencomparedwith fluid presented better wettability as produced a low wetting
the traditional MQL cooling method. TLBO method was angle(38°)comparedtomineral-basedcuttingfluid(50°).
foundtobeasuperioroptimisationtechnique,withasuccess Surface roughness was also evaluated when turning Ti-
rate of 90% and an average time of 1.09 s [18]. In another 6Al-4Vusingdifferentcuttingfluidapplicationmethods,in-
workbyAbbasetal.[19],threecoolingtechniques,including cluding dry, palm oil VOs, and a mixture of palm oil with
MQL using nanofluid aluminium oxide nanoparticles boricacid[24].Theminimumsurfaceroughnessof1.42μm
(MQLNF), dry, and conventional flood cooling have been wasobtainedusingpalmoilandchemicalvapourdeposition
also examined when turning of AIS 1045. The study was (CVD)coatedtoolatcuttingspeedof79m/min,afeedrateof
conducted at different cutting speeds, feed rates, and depth 0.206mm/rev,andadepthofcutof1mm.Thecuttingenergy
of cut using an uncoated carbide tool. The results revealed consumption of five cooling strategies, including minimum
thatMQLNFoutperformedothercoolingtechniquesinterms quantitylubricant (MQL)cooling modeusing vegetable oils
ofsurfacefinishandlowpowerconsumptionatoptimalcut- based fluid, flood, cooled air, cryogenic, and dry cooling
tingcondition(cuttingspeedof116m/min,depthofcut0.25 methods, have also been investigated when turning Ti-6Al-
mm,andfeedrateof0.06mm/rev). 4V at different cutting speeds (90 and 120 m/min) and feed
Berminghametal.[20]evaluatedfivedifferentcuttingstrat- rates(0.1and0.2mm/rev)utilisinguncoatedcarbidecutting
egies,includingdry,flood(mineraloil-based),minimumquan- tool[25].TheresultsrevealedthattheuseofMQLwithVOs
tity lubricant (MQL) VOs, laser-assisted milling (LAM), and wasassociatedwiththeleastaveragecuttingenergyconsump-
MQL/LAM during milling of Ti-6Al-4V alloy at a cutting tioninallcuttingconditionsof0.012kWhcomparedtoflood
speed of 69 m/min. Higher tool life of 28 min was reported (0.023 kWh), cooled air (0.022 kWh), cryogenic cooling
whenMQL/LAMandMQLwereusedcomparedtoflood (9 (0.020kWh),anddrycondition(0.024kWh).Thiswasattrib-
min), dry (4 min), and LAM (5 min). MQL using VOs also utedtoitssuperiorlubricityproperty,whichsignificantlyre-
producedlowertoolwearof40μmandMQL/LAMabout50 duced the cutting energy consumption. VO-based cutting
μm,whileothersachievedtoolwearlevelshigherthan200μm. fluids have also been examined when cutting other metallic
Khanna et al. [21] compared three different cooling tech- materials such as steels. The performance of a formulated
niques (dry, flood VOs based fluid, and cryogenic Liquid) water-miscibleVO-basedcuttingfluidsatfivedifferentcon-
according to cutting energy consumption and ecological im- centrations ratios including 5%, 10%, 15%, 20%, and 25%
pacts when drilling VT-20 Titanium alloy. Higher values of was evaluated when turning heat-treated AISI 1040 [6]. In
cuttingenergyrecordedfordry,flood,andcryogenicLN are thesamevein,theVOcuttingfluidswerebenchmarkedwith
2
63%,46%,and16%,respectively.ThecryogenicLN cooling dry cutting and the conventional mineral oil-based cutting
2
Int J Adv Manuf Technol (2021) 117:539–553 541
fluid under constantcutting conditionsofanaveragecutting between the input and output parameters, identify the most
speedof62m/min,afeedrateof0.4mm/rev,andadepthof significant parameters, and find the optimal setting of those
cutof1mm.Theresultsshowedthataveragesurfacerough- parameters to achieve the intended objective function. The
ness was reduced by 25% for the water-miscible VOs fluid response surface, or process yield, “Y” can be expressed by
with10%concentrationthandrymachiningandmineraloil- thefollowingsecond-orderpolynomial(regression)equation
basedcuttingfluid. [36]:
Statistical modelling represents an inexpensive means for
analysing key factors influencing parts’ quality in different
Y ¼b þ∑bx þ∑b x2þ∑b xx ð1Þ
manufacturing processes. The use of techniques such as de- 0 i i ii i ij i j
signofexperiments(DoE),RSM,andANOVAhelpedstudy
wherex aretheprocessvariablesorinputparameters,the
the impact of parameters in many manufacturing processes i
termsb ,b,b ,andb arethemodelcoefficientsthatdepend
[26, 27]. When a combination of several variables and their 0 i ii ij
ontheprocess parameters’ mainand interaction effects.The
interactions affect desired outputs, RSM is beneficial for
methodofleastsquareswasusedtodeterminetheseconstant
quantifying the relationship between such variables and the
coefficients.Design-ExpertSoftwareVersion7.0.0(Stat-Ease
obtainedresponsesurfacestooptimisetheprocess.RSMap-
Inc.,Minneapolis,USA)wasusedtoperformtheanalysis.
plied an experimental design to fit a model by least squares
In this research, four variables (process parameters) were
technique,andtosubsequentlyexaminetheproposedmodel’s
examined:theconcentrationofthecuttingfluid,cuttingspeed,
adequacy[28–31].ANOVAwasutilisedtostudytherelation-
feed rate, and the type of cutting tool. Because a nonlinear
shipbetweentheinputandoutputparameters,andtoidentify
relationship between process parameters may only be ob-
themostsignificantparameters.Finally,theresponsesurface
servedwhenmorethantwolevelsoftheparametersarecon-
plotsareemployedtolocatetheoptimumsettingofthestud-
sidered,eachparameterwasvariedonthreelevels,asshown
ied variables. Process optimisation by RSM is faster for
inTable 1. Inthisstudy,the historicaldatamoduleofRSM
analysingexperimentalresearchresultsthanothertechniques
was considered, as it allows the use of less number of para-
suchastheconventionalonefactoratatimetechnique.RSM
metriccombinations.27combinations(machiningtrials)were
has different designs such as central composite, Box-
used in the current study. It should be emphasised that to
Behnken,andone-factordesign.Incontrasttotheseschemes,
performaDoEcontaining3numericand1categoricfactors,
historical data design offers a unique advantage as it allows
andconsidering5centrepointusingBox-Behnkenorcentral
theusertheopportunitytodepictconfigurationwhichfocuses
composite designs, 51 and 57 parametric combinations, re-
inutilisingalloraportionofthecurrenttrialinformation.In
spectively, would be required. The historical data of fluid
otherwords,thereisnoimpedimenttothequantityofconfig-
concentration,cuttingspeed,feedrate,andtooltypearelisted
urationfactorsthatcanbegiveninthehistoricaldatadesign
inTable4.Adepthofcutof0.75mmwasmaintainedforall
[32].Inanearlierstudy,Saidetal.[33]hadutilisedRSMto
trials.Twooutputresponseswereconsideredinthisstudy:the
optimise the milling parametersduringmachining AlN rein-
machinedsurface’sroughnessandtoolwear.
forcedAl-Sialloymatrixcomposite,basedonhistoricaldata.
Otherresearcheshadalsoreportedtheapplicationofhistorical
2.2Experimentalwork
data module of RSM for the analysis and optimisation of
differentmetalcuttingoperations[34,35].
Thisresearchwascarriedouttocoveraresearchgapand Roundbarsof24mmdiameterand160mmlengthwereused
studytheeffectofVO-basedcuttingfluidsconcentrationand asworkpiecematerials.ThesebarsweremadeofTi-6Al-4V
operatingconditionsonsurfaceroughnessandtoolweardur- (ASTM B348 Grade 5). Titanium Metal Limited, UK, sup-
ingfloodedturningofTi-6Al-4V.Statisticalanalysishasbeen plied the workpiece materials. The chemical composition of
adoptedtooptimisethemachiningparametersaimingtomin- the alloy is shown in Table 2. All turning trials were
imise both responses. Progression of Ra and tool wear with
cuttingdistanceandmicro-hardnessatdifferentcuttingspeeds
Table1 Therangeofmatrixbuildingparameters
wasalsoevaluated.
Parameter Units Levels
2 Materials and methods 1 2 3
Cuttingfluidconcentration % 5 10 15
2.1Designofexperiments(DoE)
Cuttingspeed m/min 58 91 146
Feedrate mm/rev 0.1 0.15 0.2
The RSM and ANOVA statistical tools were employed to
Tooltype - H10A GC1115 H13A
generate the experimental plan, develop the relationship
542 Int J Adv Manuf Technol (2021) 117:539–553
Table2 ChemicalcompositionofsuppliedTi-6Al-4V(ASTMB348 2.3Measurementequipment
Grade5)[37]
Weight(%) Al Fe N H O C V Ti Theaveragesurfaceroughness(Ra)ofthemachinedsurface
was measured using a Taylor Hobson Surtronic 3 surface
Min 5 3 roughness tester, as shown in Fig. 4. Ra test was conducted
Max 6 0.4 0.05 0.015 0.2 0.08 4 Balance accordingtoISO4287andISO4288andusing0.8mmcut-
offandanevaluationlengthof4mm.
Alicona Infinite Focus G4 optical microscope was also
performed on a Graziano SAG12 Centre lathe, as shown in utilisedtomeasureandcapturethetoolflankwear(VB)im-
Fig.1.Eachtrialinvolvedacuttinglengthof120mm,anda ages. In the mainstream experiments (i.e. 27 turning tests),
newinserttipwasused.Threedifferentindexablecuttingtool toolflankwearismeasuredaftereachcuttingtrial(eachtrial
materials (coarse grain uncoated carbide H13A, fine grain involved a cutting length of 120 mm), the insert tip was re-
PVDcoatedGC1115, and mediumtocoarsegrain uncoated moved,andanewcuttingedgewasusedinordertomaintain
carbideH10A)weresuppliedbySandvikCoromant.Table3 reference(zero)toolwearcondition.Allworncuttinginserts
showsthecuttingtoolsmaterialsandtheirpropertiesusedin werefixedontoacustomised3Dprintedtoolholder;thebest
the turning trials. All inserts have a similar rhombic shape, imagequalitywasobtainedat365.54nmand11.25μmver-
ISOdesignation(CNMG120408),andchipbreakergeometry tical (Z direction) and lateral (X and Y) resolutions,
(SM).Alltoolshadthefollowingcuttingtipobliquegeome- respectively.
tries; cutting edge angle K r = 95°, rake angle γ = −6°, nose Following 27 tests, tool life trials were conducted at the
radius rε = 0.8 mm, an inclination (oblique) angle λ s = −6°, optimisedsettingandatthethree cutting speeds(i.e.58,91,
clearanceangleα=0,andtoolpoint(included)angle =80°. and146m/min).Aftereach120cuttinglength,theoperation
TheinsertsweremountedonaSandviktoolholderwiththe wasstoppedandthetoolflankwearwasmeasured.Then,the
ISOdesignation(DCLNR2525M12).Fig.2providesimages turning steps were replicated until the maximum allowable
ofthecuttinginserts,andFig.3illustratesthegeometryofthe toolflankwear,VB =0.3mm,wasreached.Alltoolwear
max
toolholderusedintheseexperiments. measurementsandtoollifetestingwereaccomplishedin ac-
A water-miscible vegetable oil-based cutting fluid cordance with ISO 8688-2 and 3685, respectively.
(Vasco1000)containing45%purevegetable oilwas usedin Additionally, micro-hardness trials were also performed at
alltests.Threeconcentrationratiosweretested(5%,10%,and optimised cutting conditions and at the lowest and highest
15%) with a constant flow rate of 0.7 l/min. The bulk flood cuttingspeeds.CircularsamplesofØ22.5×5mminthick-
cooling mode was chosen to deliver the cutting fluid to the nesswerecut,mounted,andgroundtoanalysethemachined
cutting zone through a single flexible hose. The intensity of surface’s micro-hardness. Micro-hardness was measured
the fluids was regularly monitored using a portable using Buehler Micromet II micro-hardness tester at the
refractometer. 30μmintervalbetweentwoconsecutivemeasurements.
Fig.1 Experimentalset-upfor
Ti-6Al-4Vturningtrials
Int J Adv Manuf Technol (2021) 117:539–553 543
Table3 Propertiesofcuttingtoolmaterialsusedintheexperiments[38]
Tool Elements Density(kg/m3) TRS Grainsize Hardness
(MPa) (μm) (HRA)
H13A W/Councoatedcarbide 15000 2690 ≥3.5 93
GC1115 Hardmetals/PVDcoatedcarbide(TiAlNi) 14750 2550 <1 93
H10A W/Councoatedcarbide 15100 2695 <1 94
3 Results and discussion
roughness was affected by the cutting speed, feed rate, and
tooltype, whilethe toolwear was affectedbythe fluid con-
The measured values for surface roughness and tool wear centration,cuttingspeed,feedrate,andtooltype.Also,theF-
along with the parametric combinations are presented in value gives a relative measure of the significance of the ex-
Table4.Instatisticalanalysis,leastsquarefitting(coefficient amined parameters. PCR is obtained for each parameter by
of correlation) R2 is used to describe the model fit. RSM dividing the squares term of this parameter by the total sum
method suggested that both the surface roughness and tool ofsquaresandmultiplyingby100.ThehighertheF-valueand
wear fit linear models with relatively high R2 of 92% and PCR,thestrongertheeffectofagivenfactor.Itwasclearthat
99%, respectively. The linear models representing the two the feed rate had the most significant impact on the surface
responses can be described as functions of the cutting fluid roughnessamongalltheexaminedfactors,owingtothelarg-
concentration(c),cuttingspeed(v),feedrate(f),andcutting estF-valueandPCRof145and44%,respectively.
tool type, and are expressed as in equation [2]. The coeffi- Moreover, the tool type and cutting speed were of less
cients’ values for the surface roughness and tool wear (for significance (especially the latter), with F-values of 68 and
differenttooltypes)areshowninTables5and6,respectively. 28,respectively,andPCRof41%and8%.Finally,theeffect
of cutting fluid concentration on the surface roughness was
showntobeinsignificant.TheANOVAresultshadalsodem-
Response¼b þb ðcÞþb ðvÞþb ðfÞ ð2Þ
0 1 2 3 onstrated a remarkable influence of the cutting speed on the
toolwear(F-value=7140andPCR=85%).Tooltypecomes
Table 7 shows the analysis of variance (ANOVA) F-
thesecondwithF-valueof622andPCRof15%.Lastly,and
values,p-values,andpercentagecontributionratio(PCR)for
despitethemodel’ssignificantfactors,boththefluidconcen-
eachofthestudiedprocessparametersforthesurfacerough-
tration and feed rate had relatively trivial effects on the tool
ness and tool wear. In statistical significance testing, the p-
wearwithF-valuesof5and8,respectively,andPCRofonly
valueistheprobabilityofobtainingateststatisticatleastas
0.1%each.
extremeastheonethatwasobserved,assumingthatthenull
hypothesisiscorrect.Thenullhypothesis(whichassumesthat
allparametershavenosignificanteffect)isrejectedwhenthe
p-valueislessthanthepredeterminedsignificancelevel(from
0.01to0.1)[39].Inthecurrentstudy,thep-valuewassetat
0.05(95%confidencelevel).Thismeansthatanyfactorhav-
ing p-value less than 0.05 is considered to be a significant
model parameter. This study indicated that the surface
Fig.2 Imagesofvarioustoolmaterialsutilisedintheexperiments Fig.3 Schematicviewoftoolholderanditsgeometry[38]
544 Int J Adv Manuf Technol (2021) 117:539–553
Fig.4 ImageofRameasurement
set-upusedforTi-6A-4Vma-
chinedbars
Table4 Matrixbuilding
parameterswiththemeasured Run Concentration Cuttingtool Cuttingspeed Feedrate Ra(μm) V B (μm)
valuesofSurfaceroughnessand ratio(%) (m/min) (mm/
toolwear rev)
1 5 H13A 58 0.1 0.52 29.71
2 5 H13A 58 0.1 0.51 28.88
3 5 H13A 58 0.1 0.54 30.61
4 5 GC1115 91 0.2 1.05 64.19
5 5 GC1115 91 0.2 1.02 65.43
6 5 GC1115 91 0.2 1.08 64.23
7 5 H10A 146 0.2 1.48 110.27
8 5 H10A 146 0.2 1.47 109.31
9 5 H10A 146 0.2 1.45 110.65
10 10 H13A 91 0.2 0.88 52.57
11 10 H13A 91 0.2 0.85 53.14
12 10 H13A 91 0.2 0.83 53.08
13 10 GC1115 146 0.1 0.47 96.14
14 10 GC1115 146 0.1 0.51 95.79
15 10 GC1115 146 0.1 0.49 95.22
16 10 H10A 58 0.2 1.47 52.36
17 10 H10A 58 0.2 1.52 53.16
18 10 H10A 58 0.2 1.5 53.07
19 15 H13A 146 0.2 0.78 87.81
20 15 H13A 146 0.2 0.77 86.23
21 15 H13A 146 0.2 0.71 88.16
22 15 GC1115 58 0.2 1.57 44.12
23 15 GC1115 58 0.2 1.55 45.61
24 15 GC1115 58 0.2 1.58 44.87
25 15 H10A 91 0.1 0.97 76.64
26 15 H10A 91 0.1 0.98 77.48
27 15 H10A 91 0.1 1.02 76.02
Int J Adv Manuf Technol (2021) 117:539–553 545
Table5 Responsesurfacemodel
coefficientsforthevaluesof Tooltype H10A GC1115 H13A
surfaceroughness
Coefficient Surfaceroughnessmodel Surfaceroughnessmodel Surfaceroughnessmodel
b +0.59048 +0.30825 −0.017302
o
b +9.00000E-003 +9.00000E-003 +9.00000E-003
1
b −3.09524E-003 −3.09524E-003 −3.09524E-003
2
b +6.27778 +6.27778 +6.27778
3
3.1Analysisofsurfaceroughness thetoollife,cuttingforce,chipformationandsurfacefinish.
Finally, the type of tool material was also significant. The
Figure5showstheeffectoffluidconcentration,cuttingspeed, lowest Ra was always associated with tool type H13A for
andfeedrateonthesurfaceroughnessofthemachinedcom- thesamefluidconcentration,cuttingspeed,andfeedrate.
ponents for different tool types using linear models as sug-
gestedbytheRSM.Cuttingfluidconcentrationwasfoundto 3.2Analysisoftoolwear
havea marginal impact onsurface roughness irrespective of
theemployedcuttingtool.Regardlessofthetooltype,surface Theeffectofthethreenumericprocessparameters(fluidcon-
roughnessincreasedconsistentlywithincreasingfeedrateand centration, cutting speed, and feed rate) on the tool wear is
decreasing cutting speed. However, the feed rate effect was shown inFig. 6atoc. Toolwearwasfoundtohavealinear
showntobemoreconsiderable,confirmingtheANOVAre- function of the three parameters. Nevertheless, the main nu-
sultsshowninTable7.Increasing the feed rate from 0.1 to meric factor that was found imposing the most significant
0.2 mm/rev, at constant fluid concentration and cutting effectonthetoolwearwasthecuttingspeed,andtherelation-
speed of 10% and 102 m/min, respectively, and using ship was positive. The cutting tool type was also found to
H10A cutting tool, caused the surface roughness to rise influence tool wear considerably and H13A had the lowest
from 1.03 to 1.86 μm. Increased feed rate did not secure tool wear. H13A outperformed the other tool materials in
sufficient time for the cutting fluid to carry away the heat termsofbothtoolwearandRaowingtoitssuperiorcombi-
fromthemachiningzone,leadingtohighmaterialremoval nation ofhighhot hardness, hightoughness,and hightrans-
rate but an accumulation of chips in the tool-workpiece verse rupture strength properties [38]. Higher cutting fluid
zone, resulting in higher surface roughness. concentrationwasalsofoundtoincreasetoolwearwithonly
Ontheotherhand,increasingcuttingspeedfrom58to146 afewmicronsmarginally.
m/min, at constant fluid concentration and feed rate of 10%
and0.15mm/rev,respectively,andusingH10Acuttingtool, 3.3Optimisationofprocessparameters
resultedinamarginaldropofthesurfaceroughnessfrom1.52
to 1.35 μm. This could be attributed to the higher cutting
AccordingtotheresultsdetailedinSections3.1and3.2,itcan
temperaturethathelpssoftentheworkpiecematerialandmin-
be seen that surface roughness and tool wear vary with the
imisesthecuttingforces,leadingtolowersurfaceroughness.
assessedparameterstodifferentextents.Therefore,anoptimi-
ThesefindingscoincidewithChe-Haronetal.[40]forcutting
sationstudywascarriedouttoexploretheoptimumsettingof
Ti-6Al-4V,wherethelowersurfaceroughnesswasattainedat
machiningparameters.Thedesirablesurfacefinishofthema-
higher cutting speeds. However, it is perceived that cutting
chinedcomponentcanbeachievedwhileprolongingthetool
speedshouldbecontrolledatanoptimallevel,astheimpact
life.Theobjectivefunctionwassettominimiseboththesur-
of high cutting temperature would conspicuously influence
face roughness and tool wear. The experimental data were
analysedbydesign-expertsoftware,andthegeneticalgorithm
was used to predict the process parameters based on the set
Table6 Responsesurfacemodelcoefficientsforthevaluesoftoolwear objectivefunction.Theresponseequationsdescribingsurface
roughness and tool wear in terms of the critical process pa-
Tooltype H10A GC1115 H13A
rameters(showedinEquation(2))andtherelatedcoefficients
listedinTables5and6)weresolvedsimultaneously.
Coefficient Toolwearmodel Toolwearmodel Toolwearmodel
b +14.06408 +2.57963 −9.13259 Figure7showsthecontourplotfortheoptimisationfunc-
o
tiontoobtainminimumvaluesforsurfaceroughnessandtool
b +0.15178 +0.15178 +0.15178
1
wear for a range of fluid concentrations and cutting speeds.
b +0.62489 +0.62489 +0.62489
2
Themodelsuggestedthatthebestparameterssettingtomin-
b +19.03333 +19.03333 +19.03333
3
imise average surface roughness and toolwear were5%, 58
Table7 ANOVAresultsforthe
averagesurfaceroughnessand Modelparameter Surfaceroughness Toolwear
toolwear
F-value p-value PCR% F-value p-value PCR%
Cuttingfluidconcentration 2.98 0.0987 0.9 5.33 0.0313 0.1
Cuttingspeed 27.91 <0.0001 8.4 7140.16 <0.0001 84.8
Feedrate 145.23 <0.0001 43.6 8.38 0.0087 0.1
Tooltype 68.18 <0.0001 40.9 622.32 <0.0001 14.8
m/min,and0.1mm/revforcuttingfluidconcertation,cutting concertation, 58 m/min cutting speed, 0.1 mm/rev feed rate,
speed,andfeedrate,respectively,usingthetooltypeH13A. and H13A cutting tool (suggested optimised parameters for
At this setting, the surface roughness and tool wear are pre- minimum surface roughness and tool wear). Table 8 shows
dictedtobe0.48μmand30μm,respectively. the measured values ofsurface roughness and tool wear. As
shown,theaveragevaluesofthethreesamples’surfacerough-
3.4Confirmationtestsandthedevelopmentof nessandtoolwearwere0.52μmand30μm,respectively.
surfaceroughnessandtoolwear According to the confirmation tests, good agreement was
found between the predicted and experimental values. The
Tovalidatetheresultspredictedbythedesign-expertforthe
experimentalresultsconfirmedtheappliedRSMtechnique’s
optimallevelsofmachiningparameters,additionalthreema- validity for improving the machining performance and
chining trials were carried out using 5% cutting fluid optimisingtheoperatingparameters.
Design-Expert® Software Interaction
Ra (µm) D: Cutting tool type
D1 H10A
D2 GC1115
D3 H13A
X1 = A: Fluid concentration (%)
X2 = D: Cutting tool type
Actual Factors
B: Cutting speed (m/min) = 102 C: Feed rate (mm/rev) = 0.15
5 8 10 13 15
A: Fluid concentration (%)
)mµ(
aR
(a)
2.0
1.5
1.0
0.5
0.0
Design-Expert® Software Interaction
Ra (µm) D: Cutting tool type
D1 H10A
D2 GC1115
D3 H13A
X1 = C: Feed rate (mm/rev)
X2 = D: Cutting tool type
Actual Factors
A: Fluid concentration (%) = 10 B: Cutting speed (m/min) = 102
0.10 0.13 0.15 0.18 0.20
C: Feed rate (mm/rev)
)mµ(
aR
Design-Expert® Software Interaction
Ra (µm) D: Cutting tool type
D1 H10A
D2 GC1115
D3 H13A
X1 = B: Cutting speed (m/min)
X2 = D: Cutting tool type
Actual Factors
A: Fluid concentration (%) = 10 C: Feed rate (mm/rev) = 0.15
58 80 102 124 146
B: Cutting speed (m/min)
(c)
2.00
1.50
1.00
0.50
0.00
)mµ(
aR
546 Int J Adv Manuf Technol (2021) 117:539–553
(b)
2.00
1.50
1.00
0.50
0.00
Fig.5 Effectofmachiningparametersonsurfaceroughness.aCuttingfluidconcentration,bcuttingspeed,andcfeedrate
Design-Expert® Software Interaction
Tool wear (µm) D: Cutting tool type
D1 H10A
D2 GC1115
D3 H13A
X1 = A: Fluid concentration (%) X2 = D: Cutting tool type
Actual Factors
B: Cutting speed (m/min) = 102 C: Feed rate (mm/rev) = 0.15
5 8 10 13 15
A: Fluid concentration (%)
Following the confirmation test, the progress of average averagesurfacesroughness(Ra)withcuttingdistanceatdif-
surfaces roughness (Ra) and tool wear was evaluated as a ferent cutting speeds. Generally, Ra ranged from 0.49 to
functionofcuttingdistanceattheoptimisedfluidconcentra- 1.15μm withthe cutting lengthfor different cutting speeds.
tion,feedrate,andtooltypeof5%0.1mm/revandH13Atool, Thisspanwasfoundlowerandnarrowerthanacorresponding
withdifferentcuttingspeeds.Toollifetestswerealsoconduct- Raprogressionrangeof0.8–2.5μmachievedrecentlyinNath
edatthesameconditions.Figure8showstheprogressionof et al. [41] when 1.5 l/min conventional cutting fluid was
)mµ(raewlooT
(a)
111
90
70
49
28
Design-Expert® Software Interaction
Tool wear (µm) D: Cutting tool type
D1 H10A
D2 GC1115
D3 H13A
X1 = C: Feed rate (mm/rev)
X2 = D: Cutting tool type
Actual Factors
A: Fluid concentration (%) = 10 B: Cutting speed (m/min) = 102
0.10 0.13 0.15 0.18 0.20
C: Feed rate (mm/rev)
)mµ(raewlooT
Design-Expert® Software Interaction
Tool wear (µm) D: Cutting tool type
D1 H10A
D2 GC1115
D3 H13A
X1 = B: Cutting speed (m/min) X2 = D: Cutting tool type
Actual Factors
A: Fluid concentration (%) = 10 C: Feed rate (mm/rev) = 0.15
58 80 102 124 146
B: Cutting speed (m/min)
(c)
111
90
70
49
28
)mµ(raewlooT
(b)
111
90
70
49
28
Fig.6 Effectofmachiningparametersontoolwear.aCuttingfluidconcentration,bcuttingspeed,andcfeedrate
Design-Expert® Software Tool wear (µm)
146
Tool wear (µm)
110.65
28.88
X1 = A: Fluid concentration (%) 124
X2 = B: Cutting speed (m/min)
Actual Factors
C: Feed rate (mm/rev) = 0.10
D: Cutting tool type = H13A 102
80
58
5 8 10 13 15
A: Fluid concentration (%)
)nim/m(deepsgnittuC:B
(b)
Design-Expert® Software Ra (µm)
146
Ra (µm)
1.58
77
0.47
X1 = A: Fluid concentration (%) 124
X2 = B: Cutting speed (m/min) 67
Actual Factors
C: Feed rate (mm/rev) = 0.10
D: Cutting tool type = H13A 102 58
49
80
39
Prediction 30
58
5 8 10 13 15
A: Fluid concentration (%)
)nim/m(deepsgnittuC:B
Int J Adv Manuf Technol (2021) 117:539–553 547
(a)
0.263969
0.324366
0.384763
0.44516
0.505556
Prediction 0.475954
Fig.7 Predictedoptimumfluidconcentrationandcuttingspeed(atafeedrateof0.1mm/revandusingatooltypeH13A)thatfulfilthedesiredsurface
finishandtoollife;aminimumsurfaceroughnessandbminimumtoolwear

## Page 10 text

Table8 Resultsofconfirmationexperiments 3.5Toollifetest
Experiment Surfaceroughness(μm) Toolwear(μm)
Trials at the three cutting speeds were undertaken to
1 0.52 30 perform extended tool life analysis. Tool life tests were
2 0.51 29 accomplished at the optimised setting (0.1 mm/rev feed
3 0.54 31 rate, 5% concentration ratio, and H13A tool type). Tool
Av. 0.52 30 rejection criteria were determined following ISO stan-
dards 3685 and 8688-2 for tool life testing. The ma-
chining test was ceased if one or a combination of the
floodedduringturningTi-6Al-4Vusinguncoatedmicrocrys- following took place: maximum tool flank wear (VB
B
tallinecarbidetool.Thesurfaceroughnessatthefirststage(up max of 0.3 mm), excessive chipping (i.e. flaking), or
to240mm)wasindependentofthecuttingspeed.Afterthat, catastrophic fracture of the cutting edge. Tool life can
sharpincreaseinRawasrecordedatthehighercuttingspeed be estimated with the relation:
(146m/min)withprolongingthecuttingdistanceofupto600
CD
mm.Thiscouldbeattributedtotheprecipitoustoolweardue Tool life¼ ð3Þ
F
to the rise in temperature at the cutting zone. On the other m
hand, surface roughness values at the lower cutting speed
whereCDisthetotalcuttingdistancetoreachflankwear
(58 m/min) were found steadier. This tended to retain the
criterion of 0.3 mm and F is the feed rate in mm/min
m
geometryofthetoolcuttingedgeforamoreextendedperiod.
[43]. Figure 12 illustrates the comparison of tool life at
Figure9showstooledgewearforthethreetoolsusedinthis
cutting speeds tested. Optimum tool life of 12.13 min
study.
was associated with the least cutting speed of 58 m/min.
Figure10showsaverageflankwearresultsversuscutting
This could be attributed to the reduction in temperature
distance at various cutting speeds. The results revealed that
at the machining zone, which tended to preserve the
tool wear at cutting speed of 146 m/min had exhibited a re- insert tip’s geometry for extended periods. Further, an
markablyhigherratethanthatatspeedsof58and91m/min.
argument could be made that if tool wear is of higher
This is due to heat accumulation at the tooltip [42]. On the
importance to the manufacturer than the surface rough-
other hand, at a cutting speed of 58 m/min, flank wear in-
ness of the sample, a lower cutting speed could be used.
creased steadily with prolonged cutting distance. It could be
However, this is unlikely as titanium alloys are often
concluded that tool wear was significantly affected by the
used for high precision parts where the quality, includ-
cutting speed when turning Ti-6Al-4V using VO-based cut-
ing surface finish, is paramount. In addition, the graph
tingfluidregardlessofthefluidconcentrationratio.Thiswas
shows a dramatic drop in tool life at cutting speeds of
a confirmation of the ANOVA results presented in Table 7.
91 and 146 m/min. This indicates that the cutting speed
Figure11displaystoolwearprogressofH13Atoolatadif-
has the most dominant effect on tool life regardless of
ferentcuttingdistanceand146m/mincuttingspeed,0.1mm/
the other process parameters used (i.e. feed rate, fluid
revfeedrate,and5%concentrationratio.
concentration, and tool type).
25.0 5.0 94.0 65.0 75.0 85.0 65.0 95.0
47.0
45.0 95.0
30.1
16.0 76.0
51.1
45.0 7.0 45.0
67.0
85.0 45.0
1.4
1.2
1
0.8 0.6
0.4
0.2
0
120 240 360 480 600 720 840 960 1080
)mµ(
ssenhguor
ecafrus
egarevA
548 Int J Adv Manuf Technol (2021) 117:539–553
Fig.8 Raresultsversuscutting 58 m/min cutting speed 91 m/min cutting speed 146 m/min cutting speed
lengthatdifferentcuttingspeeds
Cutting length (mm)

Table 1. Extracted table from page 10.

|  |  |  |
| --- | --- | --- |
|  |  |  |
|  |  |  |

Table 2. Extracted table from page 10.

|  |  |  |
| --- | --- | --- |
|  |  |  |

Table 3. Extracted table from page 10.

|  |  |  |
| --- | --- | --- |
|  |  |  |

Table 4. Extracted table from page 10.

|  |  |
| --- | --- |
|  |  |

Table 5. Extracted table from page 10.

|  |  |
| --- | --- |
|  |  |

Table 6. Extracted table from page 10.

|  |  |  |
| --- | --- | --- |

## Page 11 text

Fig.9 Imagesofabrasionmarks
ontestedtipsat120mmcutting
distanceandatacuttingspeedof
58m/min,0.1mm/revfeedrate,
and5%concentrationratio
3.6Analysisofmicro-hardnessresults 30μm),wherethedashedlinestandsforthenominalmicro-
hardness of the base material before the turning process. A
Micro-hardnesstestswerealsoperformedatoptimisedcutting notable increase in micro-hardness values was found near
conditionsandatthelowestandhighestcuttingspeedsof58 the surface (i.e. 330 HV at the beginning of the test, at
and 146 m/min. Figure 13 shows the results of the micro- 120 mm cutting distance, and 366 HV at the end of the test
hardnessmeasurementsfor58m/mincuttingspeedasafunc- cutting1080mm).Themicro-hardnesswasgraduallyreduced
tionofthedistancebelowthemachinedsurface(startingfrom towardsthespecimen’sinterioruntilreachingnearlythebase
36
8134.47 201
49
340.521
481
911
658.371
862
731
539.602
323
951
712.442
374
891
982
542
063
692
963
500
450
400
350
300
250
200
150
100
50
0
120 240 360 480 600 720 840 960 1080
)mµ(raew
looT
Int J Adv Manuf Technol (2021) 117:539–553 549
Fig.10 Toolwearresultsversus 58 m/min cutting speed 91 m/min cutting speed 146 m/min cutting speed
cuttinglengthatdifferentcutting
speeds
Tool wear criterion
Cutting length (mm)
Fig.11 Imagesofflankwearon
H13Aat120,360,and600mm
cuttingdistanceof146m/min
cuttingspeed,0.1mm/revfeed
rate,and5%concentrationratio

Table 7. Extracted table from page 11.

|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 862 539.602 658.371 481 340.521 731 8134.47 911 201 49 36 |  |  |  | 442 951 |  |  |  | 891 |  |  | 542 |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

Table 8. Extracted table from page 11.

|  |  |  |
| --- | --- | --- |
|  |  |  |
|  |  |  |

Table 9. Extracted table from page 11.

|  |  |  |
| --- | --- | --- |
|  |  |  |
|  |  |  |

Table 10. Extracted table from page 11.

|  |  |  |
| --- | --- | --- |
|  |  |  |
|  |  |  |

## Page 12 text

14
12.13
12
10
8
5.84
6
4
2.15
2
0
58 m/min 91 m/min 146 m/min
materialnominalhardness(i.e.297HV).Thiscouldbeattrib- stresses.Whencuttingtemperatureincreases,thereisagreater
uted to the plastic deformation resulting from the cutting tendencyforplasticdeformationofsubsequentworkpiecelay-
erandhenceincreasedmicro-hardness[28].Itwassuggested
in an investigation by [29] that a hardening effect is usually
occurredduringthecuttingprocess,mostprobablyduetothe
high compressive stresses at the cutting edge. Additionally,
abruptheatingandcoolingmighthavecontributedtothework
hardening effect during machining [30]. A noticeable incre-
mentinthemicro-hardnesswasobservedwhencomparingthe
valuesobtainedafterthefirstandfinalcuts(330and366HV,
respectively)[40].
Figure14showsthemicro-hardnessresultsforthefirstand
last cut at 146 m/min cutting speed. In general, micro-
hardness dropped from 376 to 297 HV in the base metal at
theendofthetest(600mmcuttinglength),whileadropfrom
350to270HVwasfoundatthebeginningofthecuttingtest.
It was noted that these values were within the acceptable
)nim(
efil
looT
Fig.12 Comparisonoftoollife
obtainedfordifferentcutting
58 m/min
speedsandatoptimisedcutting
parameters(0.1mm/revfeedrate, 91 m/min
5%fluidconcentrationratio,and
H13Atooltype) 146 m/min
Cutting speed (m/min)
500
450
400
350
300
250
200
150
100
50
0
0 100 200 300 400 500
)
VH(ssendrah-orciM
001
Fig.13 Micro-hardnessresults 120 mm cutting length
beneaththemachinedsurfaceat 1080 mm cutting lenth
cuttingspeedof58m/min,0.1 Nominal Micro-hardness
mm/revfeedrate,5%concentra-
tionratio,andH13Atooltype
Distance below of machined surface (µm)
500
400
300
200
100
0
0 100 200 300 400 500
)
VH(ssendrah-orciM
001
550 Int J Adv Manuf Technol (2021) 117:539–553
120 mm cutting length
600 mm Cutting Length
Nominal Micro-hardness
Distance below of machined surface (µm)
Fig.14 Micro-hardnessresultsbeneaththemachinedsurfaceatcutting
speedof146m/min,01mm/revfeedrate,5%concentrationratio,and
H13Atooltype

Table 11. Extracted table from page 12.

| 120 mm cutting length 1080 mm cutting lenth |
| --- |
| Nominal Micro-hardness |

## Page 13 text

380 376
370 366
360 358.5
350 350
350
343
340
336
330
330
320
310
300
120 360 600 800 1080
hardnessrangeforTi-6Al-4Vaerospaceparts(i.e.419.6HV & Cutting speed was a critical factor affecting tool wear,
maxand284.4HVmin).Theuseofaworntoolisanticipated withthehighestPCRof85%.
toincreasethecuttingtemperatureduetoheataccumulationat & Turning Ti-6Al-4V at a higher cutting speed produced
thetooltip,leadingtoanincreaseintheworkhardeningeffect slightlyhighersurfaceroughnesswithprolongingcutting
during the machining process. However, the material below distance.
thetoplayerofthemachinedsurfacewassofter,whichmight & RSMindicatedthattheoptimumcombinationofmachin-
beattributed tothe high-temperatureand tempering effectat ing parameters required to minimise surface roughness
thecuttinginterfacewhenturningTi-6Al-4V[24]. and tool wear is cutting speed of 58 m/min, feed rate of
Figure15showsmicro-hardnessresultsafterdifferentcut- 0.1mm/rev,5%fluidconcentration,andH13Atooltype.
ting distances in all investigated conditions at two different Atthesevalues,thepredictedsurfaceroughnessandtool
cuttingspeedsof58m/minand146m/min.Similarly,asthe wear would be 0.48 μm and 30 μm, respectively. This
cuttingdistancewasincreased,themicro-hardnessvaluesin- outcome is more beneficial to the machining industry; it
creased.However,thehighestmicro-hardnessmeasuredwas encourages manufacturers touse less fluid concentration
376HVwhenmachiningatthehighercuttingspeedof146m/ (i.e.lessamountofrawsolubleoilinwater)thathasalow
minaftertheuncoatedcarbideH13Atoolhasfailed.Incon- impactontheenvironment.
trast,atthelowercuttingspeed,amicro-hardnessof366HV
was recorded. It was alsoobserved thatwhenlongercutting
wascarriedoutwithhigherflankwear,themachinedsurface’s Nomenclature RSM, Response surface methodology; CFs, Cutting
disturbed layer’s hardness increased significantly under all Fluids; VOs, Vegetable oils; LN 2 , Cryogenic liquid nitrogen; MQL,
Minimum quantity lubricant; MQLNF, Nanofluid aluminium oxide
cuttingconditions.
nanoparticles;VMQL,Vortextube-assistedMQL;LAM,Laser-assisted
milling;x,Processvariablesorinputparameters;b ,b,b,b,Model
i 0 1 2 3
coefficients,alsowrittenasb ,b,b ,andb ;Ra,Averagesurfacerough-
0 i ii ij
4 Conclusions ness;V B ,Toolflankwear;PCR,Percentagecontributionratio;ANOVA,
Analysis of variance; HV, HardnessVickers; CVD, Chemical vapour
deposition;PVD,Physicalvapourdeposition;W/Co,Tungstencemented
FromtheresultsobtainedafterfloodedturningofTi-6Al-4V carbidewithcobaltcontent;K r ,Cuttingedgeangle;γ,Toolrakeangle;λ s ,
atdifferentoperatingparametersandcuttingfluidconcentra-
An inclination (oblique) angle; rε, Insert nose radius; ε, Tool point
(included)angle;α,Toolclearanceangle;v,Cuttingspeed(m/min);f,
tionsusingRSM,thefollowingconclusionscanbedrawn:
Feedrate(mm/rev);T ,Toollife
L
& Fluidconcentrationhasminimalornoimpactonkeyma- Authorcontribution Allauthorscontributedequally.
chiningindicatorssuchassurfaceroughnessandtoolwear
whenmachining titaniumalloysusing VO-basedcutting Funding Theauthorswouldliketoacknowledgethesupportfromthe
Libyan Ministry of Higher Education & Scientific Research and
fluid.
NorthumbriaUniversity.
& Feedratewassuggestedtobethemaincontributingfactor
forRahavingaPCRof44%,followedbycuttingtooltype Availabilityofdataandmaterials Thedatasetsgeneratedduringand/or
and cutting speed with PCR of 41 % and 8.4 %, analysedduringthecurrentstudyareavailablefromthecorresponding
respectively. authoronreasonablerequest.
)001VH
(
ssendrah-orciM
Int J Adv Manuf Technol (2021) 117:539–553 551
Fig.15 Micro-hardnessresults 58m/min cutting speed
versuscuttingdistanceatcutting 146 m/min cutting speed
speedsof58and146m/min,0.1
mm/rev,5%concentrationratio,
andH13Atooltype
Cutting distance (mm)

Table 12. Extracted table from page 13.

|  |  |
| --- | --- |
|  |  |

Table 13. Extracted table from page 13.

|  |  |
| --- | --- |
|  |  |

Table 14. Extracted table from page 13.

|  |  |
| --- | --- |
|  |  |
552 Int J Adv Manuf Technol (2021) 117:539–553
Declarations fluids. Tribol Int 114:389–401. https://doi.org/10.1016/j.triboint.
2017.04.050
11. KumarGajraniK,RaviSankarM(2017)Pastandcurrentstatusof
Ethicalapproval Thispaperdoesnotcontainanystudieswithhuman
eco-friendly vegetable oil based metal cutting fluids. Materials
participantsoranimalsperformedbyanyoftheauthors.
Today:Proceedings4(2,PartA):3786-3795.doi:https://doi.org/
10.1016/j.matpr.2017.02.275,4,3786,3795
Consenttoparticipate Authorsagreetotheauthorshiporder. 12. RS,RJHN,JSK,KrolczykGM(2021)Acomprehensivereview
onresearchdevelopmentsofvegetable-oilbasedcuttingfluidsfor
Consenttopublish Allauthorshavereadandagreedtothepublished sustainable machining challenges. J Manuf Process 67:286–313.
versionofthemanuscript. https://doi.org/10.1016/j.jmapro.2021.05.002
13. DebnathS,ReddyM,YiQ(2014)Environmentalfriendlycutting
Competinginterests Authorsdeclarenocompetinginterests. fluidsandcoolingtechniquesinmachining:areview.JCleanProd
83(0):33–47.https://doi.org/10.1016/j.jclepro.2014.07.071
Open Access This article is licensed under a Creative Commons 14. KatnaR,SuhaibM,AgrawalNJM,ProcessesM(2020)Nonedible
Attribution4.0InternationalLicense,whichpermitsuse,sharing,adap- vegetable oil-based cutting fluids for machining processes–a re-
tation,distributionandreproductioninanymediumorformat,aslongas view.35(1):1-32
yougiveappropriatecredittotheoriginalauthor(s)andthesource,pro- 15. Cecilia JA, Ballesteros Plata D, Alves Saboya RM, Tavares de
videalinktotheCreativeCommonslicence,andindicateifchangeswere Luna FM, Cavalcante CL, Rodríguez Castellón EJP (2020) An
made.Theimagesorotherthirdpartymaterialinthisarticleareincluded overview of the biolubricant production process: challenges and
inthearticle'sCreativeCommonslicence,unlessindicatedotherwiseina futureperspectives.8(3):257
credit line to the material. If material is not included in the article's 16. SharifM,PervaizS,DeiabI(2017)Potentialofalternativelubrica-
CreativeCommonslicence and yourintendeduse is not permitted by tion strategies for metal cutting processes: a review. Int J Adv
statutoryregulationorexceedsthepermitteduse,youwillneedtoobtain ManufTechnol89(5):2447–2479.https://doi.org/10.1007/s00170-
permission directly fromthecopyrightholder. Toview a copy ofthis 016-9298-5
licence,visithttp://creativecommons.org/licenses/by/4.0/. 17. MiaM,GuptaMK,LozanoJA,CarouD,PimenovDY,Królczyk
G,KhanAM,DharNRJJoCP(2019)Multi-objectiveoptimization
and life cycle assessment of eco-friendly cryogenic N2 assisted
turningofTi-6Al-4V.210:121-133
18. Singh G, Pruncu CI, Gupta MK, Mia M, Khan AM, Jamil M,
PimenovDY,SenB,SharmaVSJM(2019)Investigationsofma-
References
chining characteristics in the upgraded MQL-assisted turning of
puretitaniumalloysusingevolutionaryalgorithms.12(6):999
1. EzugwuE,DaSilvaR,SalesW,MachadoA(2017)Overviewof 19. AbbasAT,GuptaMK,SolimanMS,MiaM,HegabH,LuqmanM,
themachiningoftitaniumalloys.In:ReferenceModuleinEarth DYJTIJoAMTP(2019)Sustainabilityassessmentassociatedwith
SystemsandEnvironmentalSciencesElsevierdoi:https://doi.org/ surface roughness and power consumption characteristics in
10.1016/B978-0-12-409548-9.10216-7
nanofluid.MQL-assistedturningofAISI1045steel105(1):1311–
2. BenedictoE,RubioEM,CarouD,SantacruzC(2020)Theroleof 1327
surfactantstructureonthedevelopmentofasustainableandeffec- 20. BerminghamM,SimW,KentD,GardinerS,DarguschM(2015)
tivecuttingfluidformachiningtitaniumalloys.10(10):1388
ToollifeandwearmechanismsinlaserassistedmillingTi–6Al–
4V. Wear 322–323(0):151–163. https://doi.org/10.1016/j.wear.
3. VeigaC,DavimP,LoureiroA(2013)Reviewonmachinabilityof
2014.11.001
titaniumalloys:theprocessperspective.RevAdvMaterSci34(2):
148–164 21. KhannaN,ShahP,WadhwaJ,PitrodaA,SchoopJ,PusavecFJPC
(2021)Energyconsumptionandlifecycleassessmentcomparison
4. Castellanos S, Cavaleiro A, Jesus A, Neto R, Alves JL (2019)
Machinability of titanium aluminides. Review 233(3):426–451. ofcuttingfluidsfordrillingtitaniumalloy.98:175-180
22. Gaurav G, Sharma A, Dangayach G, Meena MJJoCP (2020)
https://doi.org/10.1177/1464420718809386
Assessmentofjojobaasapureandnano-fluidbaseoilinminimum
5. SharifS,RahimE,SasaharaH(2012)Machinabilityoftitanium
quantity lubrication (MQL) hard-turning of Ti–6Al–4V: A step
alloys in drilling. In: Titanium Alloys-Towards Achieving
towardssustainablemachining.272:122553
Enhanced Properties for Diversified Applications. InTech,
23. Mahadi M, Choudhury I, Azuddin M, Yusoff N, Yazid A,
MachinabilityofTitaniumAlloysinDrilling,
NorhafizanAVegetableoil-basedlubricationinmachining:issues
6. SrikantR,RamanaV(2015)Performanceevaluationofvegetable
andchallenges.In:IOPConferenceSeries:MaterialsScienceand
emulsifierbasedgreencuttingfluidinturningofAmericanIronand
Engineering,2019.vol1.IOPPublishing,p012003
SteelInstitute(AISI)1040steel–aninitiativetowardssustainable
24. M. VENKATA RAMANA GKMR,D. HANUMANTHA RAO
manufacturing.JCleanProd108(PartA):104–109.https://doi.org/
(2013)Effectofprocessparametersonsurfaceroughnessinturning
10.1016/j.jclepro.2015.07.031
oftitaniumalloyunderdifferentconditionsoflubrication.Recent
7. KuramE,OzcelikB,DemirbasE(2013)Environmentallyfriendly AdvancedinRobotics,AeronauticalandMechnicalEngineering:
machining:vegetablebasedcuttingfluids.In:GreenManufacturing 83-91
ProcessesandSystems.Springer,pp23–47
25. DeiabI,RazaS,PervaizS(2014)Analysisoflubricationstrategies
8. Wickramasinghe K, Sasahara H, Abd Rahim E, Perera GJJoCP for sustainable machining during turning of titanium Ti-6Al-4V
(2020)GreenMetalworkingFluidsforsustainablemachiningap- alloy. Procedia CIRP 17(0):766–771. https://doi.org/10.1016/j.
plications.Review257:–120552
procir.2014.01.112
9. Vegetable-oilbasedmetalworkingfluidsresearchdevelopmentsfor 26. ElsayedM,GhazyM,YoussefY,EssaK(2019)Optimizationof
machiningprocesses:survey, applications and challenges(2014) SLM process parameters for Ti6Al4V medical implants. Rapid
ManufacturingReview.Accessed15/6/2016 PrototypJ25:433–447
10. OsamaM,SinghA,WalvekarR,KhalidM,GuptaT,YinW(2017) 27. El-SayedMA(2016)ThebehaviourofbifilmdefectsincastAl-
Recent developments and performance review of metal working 7Si-Mgalloy.PLoSOne11(8):e0160633
Int J Adv Manuf Technol (2021) 117:539–553 553
28. El-SayedMA,EssaK,GhazyM,HassaninH(2020)Designopti- 36. KleinbaumD,KupperL,MullerK(1988)Appliedregressionanal-
mizationofadditivelymanufacturedtitaniumlatticestructuresfor ysisandothermultivariablemethods.In:Appliedregressionanal-
biomedicalimplants.IntJAdvManufTechnol:1–12 ysisandothermultivariablemethods.pp718-718
29. Hassanin H, Alkendi Y, Elsayed M, Essa K, Zweiri Y (2020) 37. Titaniummetals (2021) Ti-6Al-4V (ASTM B348 Grade 5).
Controllingthepropertiesofadditivelymanufacturedcellularstruc- Titanium Metals UK Ltd. https://www.titaniummetals.co.uk/
turesusing machinelearningapproaches.Adv EngMater22(3): contact_titanium_metals.html. Accessed Accessed on 7/01/2021
1901338 2021
30. Hassanin H, Modica F, El-Sayed MA, Liu J, Essa K (2016) 38. SandvikC(2021)Cuttingtoolmaterials.Sandvikcoromant.https://
ManufacturingofTi–6Al–4Vmicro-implantablepartsusinghybrid
www.sandvik.coromant.com.AccessedAccessedon06/01/2021
selectivelaser melting andmicro-electricaldischarge machining. 39. MontgomeryDC(2017)Designandanalysisofexperiments.John
AdvEngMater18(9):1544–1549
wiley&sons,
31. DelReF,DixM,TagliaferriF(2019)Grindingburnonhardened
40. Che-HaronC,JawaidA(2005)Theeffectofmachiningonsurface
steel: characterizationof onset mechanisms bydesignof experi- integrityoftitaniumalloyTi–6%Al–4%V.JournalofMaterials
ments.IntJAdvManufTechnol101(9):2889–2905
Processing Technology 166 (2):188-192. doi:https://doi.org/10.
32. NookarajuBC,SohailM,KarthikeyanR(2020)Experimentalin-
1016/j.jmatprotec.2004.08.012
vestigationandoptimizationofprocessparametersofhybridwick
41. NathC,KapoorS,SrivastavaA,IversonJ(2013)Effectoffluid
heatpipeusingwithRSMhistoricaldatadesign.MaterialsToday:
concentrationintitaniummachiningwithanatomization-basedcut-
Proceedings 46:36–43. https://doi.org/10.1016/j.matpr.2020.05.
ting fluid (ACF) spray system. J Manuf Process 15(4):419–425.
634
https://doi.org/10.1016/j.jmapro.2013.06.002
33. SaidMSM,GhaniJA,KassimMS,TomadiSH,HassanC,Haron
42. P.ZemanJM(2014)CUTTINGTOOLDEVELOPMENT FOR
C,JayaTComparisonbetweenTaguchimethodandresponsesur-
EFFECTIVEMILLINGOFTI6AL4VPaperpresentedatthe11th
facemethodology(RSM)inoptimizingmachiningcondition.In:
InternationalConferenceonHighSpeedMachiningSeptember11-
Proceeding of 1st International Conference on Robust Quality
12,2014
Engineering,2013.pp60-68
34. Mohan MM, Sagar N, Kumar ML, Goud EV (2015) Multi– 43. Ostwald K (1995) Technology of Machine Tools. Forth edn.
McGraw-Hill,
objective optimization of machining parameters of EN36 Steel
using RSM.InternationalJournalofScientificResearchinengi-
neeringandTechnology4 Publisher’snote SpringerNatureremainsneutralwithregardtojurisdic-
35. DurejaJ,SinghR,BhattiMS(2014)Optimizingflankwearand tionalclaimsinpublishedmapsandinstitutionalaffiliations.
surfaceroughnessduringhardturningofAISID3steelbyTaguchi
andRSMmethods.ProdManufRes2(1):767–783