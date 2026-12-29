### v1.64.0
## What's Changed
* fix(rules): skip [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) on strings holding a DefinitionSubstitutions placeholder by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5149
* fix(rules): count VectorIndexes SearchSchema attributes in [E3039](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3039) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5150
* fix(conditions): resolve Fn::FindInMap with literal keys inside Fn::Equals by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5130
* fix(scripts): use a raw f-string for the RDS engine version pattern by @esetnik in https://github.com/aws-cloudformation/cfn-lint/pull/5141
* fix(conditions): only exclude shared-parameter Equals pairs when both compare to literals by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5143
* test: cover every Fn::If target in launch template VPC checks by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5138
* test: cover boolean operands in Equal.is_static by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5142
* fix([E3015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3015)): accept an empty string resource Condition by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5159
* fix([E3051](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3051)): exclude ChangeCalendar SSM documents by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5160
* fix([E3023](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3023)): allow escaped quotes in TXT records and empty CAA issue values by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5154
* fix([E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001)): allow a string resource-level Version on non-custom resources by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5155
* fix([E3064](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3064)): include GetAtt attribute and Sub variables in endpoint key by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5156
* test([E3064](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3064)): cover _resolve_key fallback branches by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5169
* fix(conditions): accept empty string Condition in [E6005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6005), [W1001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1001) and [E3005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3005) by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5162
* fix(parameters): check quoted, float and zero-bound Default constraints in [E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015) by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5168
* fix: handle empty, zero and non-string values in Fn::ForEach collections by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5121
* fix([E3019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3019)): report duplicate DataZone project memberships for the same member by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5123
* fix([E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029)): exempt AWS variables API Gateway resolves in OpenAPI bodies by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5003
* fix([E3635](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3635)): add Neptune x2iezn and x2iedn instance classes missing from pricing data by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/4973
* fix([E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601)): resolve Fn::If branches when checking StartAt targets by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4892
* fix([E3004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3004)): ignore cycles that cannot occur under Fn::If branches and resource Conditions by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4916
* fix([E3695](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3695)): compare ElastiCache Engine without regard to case by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5177
* fix(rds): accept SQL Server major-only EngineVersion in [E3691](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3691) by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5180
* fix(iam): allow wildcard partition in SQS and SNS resource policy ARNs ([E3514](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3514)) by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5184
* fix([E3004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3004)): ignore Serverless::Api Tags cycle unless PropagateTags is enabled by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5193
* fix([E1021](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1021),[E1022](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1022)): allow Fn::ToJsonString as a Fn::Join list item by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5196
* fix([E1024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1024)): accept IPv6 CIDR notation in Fn::Cidr ipBlock by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4863
* fix(conditions): relate Fn::Equals through Fn::FindInMap on a Ref by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5179
* fix(transforms): resolve Fn::Join and Fn::Split in Fn::ForEach collections by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5197
* fix(scripts): skip unreachable Regions in the Neptune instance class update by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5206
* fix(custom-rules): read the level after the value by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5198
* fix(cli): lint once per parameter file, not again without parameters by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5199
* fix(config): command line wins over the config file for merged dicts by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5200
* fix(metadata): accept include_checks and parameters in template metadata by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5201
* docs: use the override spec key names the code reads by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5203
* perf(rules): look up child rules by key by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5204
* test([E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015)): cover quoted, float and zero-bound Default cases by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5171
* fix(cli): read the template from standard input when given a dash by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5202
* fix([E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002)): accept canonicalised CIDRs, keep prefix list entries strict by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5195
* Update CloudFormation schemas to 2026-12-17 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/5146

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.63.0...v1.64.0

### v1.63.0
## What's Changed
* fix([E3638](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3638),[E3639](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3639)): do not relabel other rules' warnings as findings by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/5118
* fix(conditions): check all Fn::If branches in cfnGather rules by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4869
* fix(rds): only mark a shortened EngineVersion prefix deprecated when no available version remains under it by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4931
* feat([E6103](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6103)): flag duplicate output Export names in a template by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5070
* Fix [E3716](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3716) false positive on layer versions over 3 digits by @axchadxs in https://github.com/aws-cloudformation/cfn-lint/pull/4865
* fix([E8007](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8007)): report undefined Condition names as [E8007](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8007) by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4900
* fix([E7010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E7010)): report Mappings section over the 200-mapping limit by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4907
* fix([E2010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2010)): report Parameters section over the 200-parameter limit by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4904
* fix([E3733](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3733)): flag ConfigurationEndPoint GetAtt on cluster mode disabled replication groups by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5052
* fix(transforms): limit total Fn::ForEach expansion size by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5128
* chore(deps-dev): update coverage requirement from >=7.17.4 to >=7.18.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/5090
* test: cover SAM dependency graph fallback paths by @proton0210 in https://github.com/aws-cloudformation/cfn-lint/pull/4827
* fix: do not crash rules on a Parameters section that is not an object by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5124
* fix(cli): write --output-file as UTF-8 by @ppcvote in https://github.com/aws-cloudformation/cfn-lint/pull/5125
* fix(conditions): check every Fn::If target of a cfnGather reference by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5134
* fix(cli): keep ':' and '=' in --configure-rule values by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5135
* fix([W7001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W7001)): guard against non-object Mappings section by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5133
* fix(conditions): use equals_string for Fn::Equals operands in Equal by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5132
* Update CloudFormation schemas to 2026-12-10 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/5033
* test(rds): update engine version deprecation cases for new schema data by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5144

## New Contributors
* @axchadxs made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4865
* @ppcvote made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/5125

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.62.0...v1.63.0

### v1.62.0
## What's Changed
* fix: report every ignored block device mapping key in [W3698](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3698) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5009
* fix([W1040](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1040)): report resolved Fn::ToJsonString errors under [W1040](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1040) by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/4969
* fix([E3675](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3675)): Validate primary node and standalone EMR instance types by @protonnegativo in https://github.com/aws-cloudformation/cfn-lint/pull/4940
* fix([W1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1019)): pass the whole Fn::Sub value to child rules by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4964
* fix: harden local nested stack TemplateURL path containment by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5054
* chore(deps): update pyyaml requirement from >=6.0.3 to >=6.0.4 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/5060
* chore(deps-dev): update coverage requirement from >=7.16.2 to >=7.17.4 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/5059
* fix([E8004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8004),[E8005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8005),[E8006](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8006)): report literal operands in Fn::And, Fn::Not and Fn::Or by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4913
* fix([E3010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3010)): count post-transform resources on SAM templates by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4889
* fix([I3510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3510)): match every ARN format listed for a resource type by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/4970
* fix(conditions): count only satisfiable scenarios toward the limit by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/5061
* perf(conditions): answer each satisfiable question once by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/5051
* fix(iam): accept repeated empty Sids in identity and trust policies by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/5037
* fix(conditions): relate Fn::Equals through Fn::FindInMap on a Ref by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/5062
* fix([E3684](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3684)): allow an empty Matcher on non-HTTP health checks by @blacksoxx in https://github.com/aws-cloudformation/cfn-lint/pull/5001
* fix: skip non-object Metadata cfn-lint config in get_directives by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5042
* fix([E1018](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1018)): allow Fn::GetStackOutput in Fn::Split by @lyn1dev in https://github.com/aws-cloudformation/cfn-lint/pull/5057
* fix([E2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2530)): check SnapStart runtime support on AWS::Serverless::Function by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4859
* fix([E9001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E9001)): match whole elements in custom rule IN/NOT_IN sets by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5035
* fix(conditions): import itertools in _conditions by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5068
* fix([E1050](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1050)): validate every dynamic reference in a string by @pcbeingused33 in https://github.com/aws-cloudformation/cfn-lint/pull/5050
* fix([E3698](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3698)): treat Ref and GetAtt RestApiId as the same RestApi by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5025
* fix([E3640](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3640),[E3642](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3642),[E3643](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3643),[E3644](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3644)): source SageMaker instance types from the API by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5028
* fix(elbv2): report ProtocolVersion on non-HTTP/HTTPS target groups ([E3683](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3683)) by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4891
* fix(conditions): do not validate resources, outputs, or Fn::If branches that can never be reached by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5077
* feat([E3727](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3727)): report PrefixList Entries exceeding MaxEntries by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5096
* fix([E3043](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3043)): resolve nested template paths within the working directory by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5097
* feat(scripts): generate EC2 instance types from DescribeInstanceTypeOfferings by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5099
* feat(scripts): generate GameLift instance types from DescribeEC2InstanceLimits by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5100
* fix([E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029)): cache compiled patterns in RegexDict by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5083
* fix([E6101](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6101)): resolve GetAtt on AWS::Serverless::WebFunction against the generated Lambda WebFunction by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5014
* test: cover a missing generated schema for SAM WebFunction by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5113
* test: cover RegexDict.clear by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5112
* perf([E3004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3004)): find dependency cycles in one pass by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5111
* fix([E8001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8001)): do not report Fn::Transform condition bodies by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5105
* fix([E3027](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3027)): accept comma-space cron fields and print the full expression by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5106
* fix([E3059](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3059)): only validate subnets attached to the VPC by VpcId by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5073
* fix([E3724](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3724)): do not relabel foreign-rule errors from Globals values by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5069
* fix([E2002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2002)): report lists of SSM parameter types as errors by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4928
* fix(template): remove exponential recursion in scenario value resolution by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5089
* fix([E1010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1010)): resolve GetAtt pointers on SAM WebFunction against the generated resource schema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5115
* fix([E1040](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1040)): check GetAtt against formats carried only in anyOf by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5095
* fix(decode): parse JSON templates that contain raw C1 control characters by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5116

## New Contributors
* @protonnegativo made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4940
* @lyn1dev made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/5057

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.61.0...v1.62.0

### v1.61.0
## What's Changed
* chore: remove Python 3.10 support (EOL October 2026) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5006
* Fix [E3696](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3696): also flag ApplicationLogLevel when LogFormat is Text by @badmintoncryer in https://github.com/aws-cloudformation/cfn-lint/pull/5027
* Update CloudFormation schemas to 2026-11-19 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/5012
* Fix [E3717](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3717): raise the Timeout maximum to 1800 for functions without CapacityProviderConfig by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/5030

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.60.1...v1.61.0

### v1.60.1
## What's Changed
* Fix [E1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1011): skip FindInMap key errors when the key comes from a pseudo parameter by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/5011
* Update CloudFormation schemas to 2026-11-11 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4998

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.60.0...v1.60.1

### v1.60.0
## What's Changed
* Fix [E3697](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3697): measure Lambda environment size as compact JSON bytes by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4860
* docs(kiro): make blast radius a first-class review question by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4954
* Fix [E3051](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3051): stop firing on Content behind an intrinsic function by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4956
* Fix [E0002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E0002): report errors from rule collections that do not register RuleError by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4908
* fix: let `api.lint()` run a Rules collection passed by the caller by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4909
* fix: raise `SchemaPatchError` instead of exiting from schema patching by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4911
* Fix [E3045](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3045): flag AccessControl with BucketOwnerEnforced OwnershipControls by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4792
* Allow array form for AWS::CloudFormation::Init commands by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4809
* Fix [E1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1011): skip FindInMap key errors when map name comes from a parameter Default by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4810
* Fix [E3051](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3051): validate SSM Document Content given as a JSON string by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4902
* fix: stop `Runner.__init__` exiting on an unresolvable template glob by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4966
* Fix [E2011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2011)/[E7002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E7002): report [I2011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I2011) and [I7002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I7002) for names near the limit by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4965
* Fix [E1700](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1700): stop rejecting rule names CloudFormation accepts by @pcbeingused333 in https://github.com/aws-cloudformation/cfn-lint/pull/4924
* Fix [E3530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3530): accept sts root and federated-user principals by @pcbeingused333 in https://github.com/aws-cloudformation/cfn-lint/pull/4927
* Fix [E3530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3530): flag NotPrincipal, group ARNs, and string "*" in role trust policies by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4862
* Fix [E1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1011): emit compact JSON from the Fn::ToJsonString resolver by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4972
* Fix [E1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1011): report bad Fn::FindInMap keys in unconstrained positions by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4919
* Fix [E2529](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2529): count subscription filters per condition scenario by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4917
* Fix [E3510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3510): accept an empty Sid, repeated or not by @pcbeingused333 in https://github.com/aws-cloudformation/cfn-lint/pull/4937
* Remove the dead `E6004` outputs name rule by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4983
* Fix [E3026](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3026): skip NumCacheClusters check for cluster mode groups sized by NodeGroupConfiguration or ReplicasPerNodeGroup by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4920
* Fix [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601): accept Task resource ARNs from every partition by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4978
* fix(iam): accept IAM principal ARNs from every partition by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4976
* fix(context): resolve AWS::Partition and AWS::URLSuffix in every region by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4980
* chore: let the triage agent ask before pr create/comment by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4988
* Fix [E3046](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3046): allow the awslogs flush-interval and buffered-events options by @pcbeingused333 in https://github.com/aws-cloudformation/cfn-lint/pull/4925
* fix(conditions): pair each Fn::Equals once when building condition CNF by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4987
* Fix [E3006](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3006): decide Fn::Equals on AWS::Partition from the region by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4982
* perf: deduplicate matches with a set by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4910
* Fix [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601): support state-level JSONata and JSONata numeric fields by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4947
* fix: exclude the test directory from bandit by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4989
* perf(conditions): solve each set of condition pins once by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4992
* Update PyPI workflow and snapshot results script by @satyakigh in https://github.com/aws-cloudformation/cfn-lint/pull/4990
* Fix [E3009](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3009): require `command` in cfn-init commands entries by @moneytool in https://github.com/aws-cloudformation/cfn-lint/pull/4914
* ci: publish to pypi before uploading the release asset by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4996
* Fix [E3692](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3692): allow Multi-AZ read replicas and omitted StorageType by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4963
* Update CloudFormation schemas to `2026-11-05` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4955

## New Contributors
* @pcbeingused333 made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4924

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.59.0...v1.60.0

### v1.59.0
## What's Changed
* test(conditions): cover add_equivalence branches by @moneytool in https://github.com/aws-cloudformation/cfn-lint/pull/4790
* Fix [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002)/[E6101](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6101): don't crash when a resource or output condition can never be true by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4786
* Fix crash when a resource's Metadata is not an object by @Neg23 in https://github.com/aws-cloudformation/cfn-lint/pull/4784
* Fix [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601): stringify path segments so array indices do not crash message formatting by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4782
* Fix [E1017](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1017): allow Fn::If and nested Fn::Select as the Fn::Select index by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4793
* Add [E1001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1001): require at least one resource in the Resources section by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4781
* fix: Check the length of a template Description that mentions a dynamic reference by @sayaksatpathi in https://github.com/aws-cloudformation/cfn-lint/pull/4765
* Fix [E8001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8001): stop rejecting condition names CloudFormation accepts by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4787
* Fix crash when the template Metadata is not an object by @Neg23 in https://github.com/aws-cloudformation/cfn-lint/pull/4807
* Fix [E3004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3004): evaluate SAM resource dependency cycles before reporting by @proton0210 in https://github.com/aws-cloudformation/cfn-lint/pull/4755
* Fix [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029): skip where CloudFormation doesn't evaluate Fn::Sub by @Thanatos9404 in https://github.com/aws-cloudformation/cfn-lint/pull/4759
* Fix [E8001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8001): report non-string condition names instead of crashing by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4814
* fix: Validate --registry-schemas types against their schema again by @sayaksatpathi in https://github.com/aws-cloudformation/cfn-lint/pull/4763
* Fix [E3620](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3620): Add db.serverless to the DocumentDB instance classes by @Thanatos9404 in https://github.com/aws-cloudformation/cfn-lint/pull/4761
* Fix [E3670](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3670): Use full xlarge names for Amazon MQ instance types by @Thanatos9404 in https://github.com/aws-cloudformation/cfn-lint/pull/4760
* feat: add Python 3.15 support by @botantony in https://github.com/aws-cloudformation/cfn-lint/pull/4764
* Fix [E3690](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3690)/[E3691](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3691): accept neptune and sqlserver-dev engines by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4830
* Fix [E3049](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3049): don't report when HealthCheckPort is omitted by @Neg23 in https://github.com/aws-cloudformation/cfn-lint/pull/4829
* Fix [E1152](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1152): accept resolve:ssm: ImageId on AWS::EC2::Instance by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4828
* feat(kiro): add issue-triage, issue-worker, and pr-reviewer agents by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4831
* fix(formats): match an anyOf of formats on the source schema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4832
* Update tests for schema changes by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4864
* fix(conditions): extend Fn::Equals mutual-exclusion beyond AllowedValues parameters by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4805
* Fix [E3688](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3688): false positives on IpProtocol "-1", icmpv6 and "ICMP" rules by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4806
* chore(deps): bump setuptools from 84.0.0 to 84.2.1 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4861
* Update tests for schema changes by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4872
* feat(kiro): widen triage issue access, machine-generate permissions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4868
* Fix [E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019): resolve SAM generated Version/Alias references in Fn::Sub by @moneytool in https://github.com/aws-cloudformation/cfn-lint/pull/4798
* Fix [E3720](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3720): do not require StorageEncrypted on RDS read replicas by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4842
* docs: rank deployment above probes in agent evidence hierarchy by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4867
* Fix [E3690](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3690)/[E3691](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3691): allow major-only EngineVersion for mysql and mariadb by @moneytool in https://github.com/aws-cloudformation/cfn-lint/pull/4796
* Fix [E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015): compare Default as CloudFormation strings by @moneytool in https://github.com/aws-cloudformation/cfn-lint/pull/4797
* docs: check quota adjustability before encoding a limit by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4895
* Fix [E3005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3005): skip DependsOn check when target condition is always true by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4843
* Fix [E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001): allow a string resource-level Description by @blacksoxx in https://github.com/aws-cloudformation/cfn-lint/pull/4922
* Fix [E3671](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3671): Set gp3 Iops limits per resource type by @Thanatos9404 in https://github.com/aws-cloudformation/cfn-lint/pull/4866
* Test [W3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3001): pin that a resource-level Description does not warn by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4923
* Fix [E3671](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3671): allow gp3 Iops from 100 and warn when it is raised by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4930
* Fix [E3051](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3051): skip Automation schema for AppConfig SSM document types by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4844
* docs(kiro): narrow the validate-template prohibition to provider-owned constraints by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4932
* Add [E1165](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1165): AWS::IAM::Role.Name format keyword by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4936
* Remove rule `E3511` in favour of the [E1156](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1156) role ARN format by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4942
* Fix [E3615](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3615): Allow a CloudWatch alarm Period of 20 by @Thanatos9404 in https://github.com/aws-cloudformation/cfn-lint/pull/4905
* Update schemas (AdditionalSpecs/LmbdRuntimeLifecycle.json): Lambda runtime lifecycle dates from AWS docs by @hoganbr-amzn in https://github.com/aws-cloudformation/cfn-lint/pull/4943
* Fix [E2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2531)/[W2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2531)/[E2533](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2533): handle unscheduled Lambda runtime block dates by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4945
* Fix [E3695](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3695): Allow redis EngineVersion 6.x on CacheCluster by @Thanatos9404 in https://github.com/aws-cloudformation/cfn-lint/pull/4906
* Fix [E3062](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3062): scope DBInstanceClass enum per engine by @Varshith-Kali in https://github.com/aws-cloudformation/cfn-lint/pull/4870
* fix(scripts): only collect orderable options for available RDS versions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4946
* Update CloudFormation schemas to `2026-10-28` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4808
* fix(config): only accept `append_rules` and `output_file` from the CLI, `--config-file`, or `~/.cfnlintrc` by @abouzou in https://github.com/aws-cloudformation/cfn-lint/commit/7bdcb335b595a66eb83bc74590d88f982155a4ad
* Update python runtime to python 3.13 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4952

## New Contributors
* @Varshith-Kali made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4786
* @Neg23 made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4784
* @sayaksatpathi made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4765
* @Thanatos9404 made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4759
* @botantony made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4764
* @blacksoxx made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4922
* @hoganbr-amzn made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4943
* @abouzou made their first contribution in https://github.com/aws-cloudformation/cfn-lint/commit/7bdcb335b595a66eb83bc74590d88f982155a4ad

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.58.0...v1.59.0

### v1.58.0
## What's Changed
* test(getatts): add NumberOfAssociations to NetworkFirewall::Firewall by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4788
* fix: handle SAM RestApi stage references by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4730
* fix(lambda): update SnapStart supported regions by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4740
* fix: Allow object form of CodeUri in SAM Globals.Function by @moneytool in https://github.com/aws-cloudformation/cfn-lint/pull/4741
* fix(conditions): avoid exponential CNF when registering conditions by @moneytool in https://github.com/aws-cloudformation/cfn-lint/pull/4742
* fix(formats): register log group name validation correctly by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4745
* fix: validate every required deployment parameter by @proton0210 in https://github.com/aws-cloudformation/cfn-lint/pull/4753
* fix: defer unresolved gathered property comparisons by @proton0210 in https://github.com/aws-cloudformation/cfn-lint/pull/4754
* Update CloudFormation schemas to 2026-10-20 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4727

## New Contributors
* @moneytool made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4741
* @proton0210 made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4753

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.57.2...v1.58.0

### v1.57.2
## What's Changed
* Support changes required for Python 3.15 by @s-t-e-v-e-n-k in https://github.com/aws-cloudformation/cfn-lint/pull/4717
* chore(deps-dev): update coverage requirement from >=7.16.1 to >=7.16.2 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4732

## New Contributors
* @s-t-e-v-e-n-k made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4717

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.57.1...v1.57.2

### v1.57.1
## What's Changed
* chore(deps-dev): update coverage requirement from >=7.2.1 to >=7.16.1 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4720
* Update CloudFormation schemas to `2026-09-28` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4716
* update [W1101](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1101): Report every YAML alias, including scalars by @esetnik in https://github.com/aws-cloudformation/cfn-lint/pull/4724

## New Contributors
* @esetnik made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4724

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.57.0...v1.57.1

### v1.57.0
## What's Changed
* fix: Require ProvisionedThroughput when DynamoDB BillingMode is omitted by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4702
* fix [E3700](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3700): Skip first-stage check for conditional stage entries by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4701
* fix: Escape hyphen in SSM dynamic reference pattern by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4700
* add [E3725](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3725): FSx FileSystemType-specific StorageCapacity by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4708
* docs: Refresh stale .kiro steering and prompts by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4710
* fix: reject `Fn::Select` lifecycle policies without transform by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4704
* chore(deps): bump pyinstaller from `6.22.2` to `6.22.3` in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4713
* refactor: simplify `Fn::Select` lifecycle policy error metadata by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4711
* fix: resolve every index `Fn::Select` can take by @ashvinctrl in https://github.com/aws-cloudformation/cfn-lint/pull/4705
* Update CloudFormation schemas to `2026-09-17` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4703
* feat: Add metadata context validation rules (I4010, I4011, I4012) by @chrisqm-dev in https://github.com/aws-cloudformation/cfn-lint/pull/4655
* add [I4010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I4010): Template or architecture-relevant resource has no Context block by @chrisqm-dev in https://github.com/aws-cloudformation/cfn-lint/pull/4708
* add [W4011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W4011): Context block has no 'why' by @chrisqm-dev in https://github.com/aws-cloudformation/cfn-lint/pull/4708
* add [W4012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W4012): Context field does not match the schema by @chrisqm-dev in https://github.com/aws-cloudformation/cfn-lint/pull/4708

## New Contributors
* @ashvinctrl made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4705

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.56.3...v1.57.0

### v1.56.3
## What's Changed
* fix [W1028](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1028): scope to enclosing `Fn::If` pins by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4690
* fix [E1017](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1017): report out-of-bounds `Fn::Select` on a literal list by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4695
* fix [E1010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1010): report clean error for Fn::GetAtt string form without an attribute by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4696
* Update CloudFormation schemas to `2026-09-10` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4691
* fix [W1101](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1101): resolved `Fn::FindInMap` should not share identity (W1101 false positive) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4698

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.56.2...v1.56.3

### v1.56.2
## What's Changed
* fix: Allow intrinsics in SAM Globals properties by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4683
* add [E3717](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3717): Lambda Timeout limit based on CapacityProviderConfig by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4685
* fix [E2529](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2529): Raise CloudWatch Logs subscription filter limit to 5 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4688
* Avoid `maxProperties` warnings for single-property schemas by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4686
* Allow `Fn::GetAZs` in `Fn::Join` values by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4677

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.56.1...v1.56.2

### v1.56.1
## What's Changed
* fix(ecs): Support 32 vCPU Fargate task definitions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4668
* Guard against YAML alias amplification (billion laughs) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4670
* fix: Type-check resource Refs in `UpdatePolicy`/`CreationPolicy` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4676
* Update CloudFormation schemas to `2026-09-08` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4667

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.56.0...v1.56.1

### v1.56.0
## What's Changed
* test(functions): assert `FindInMap` rejects non-DefaultValue 4th item without transform by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4639
* fix: Prevent path traversal in nested stack `TemplateURL` resolution by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4640
* fix: Require object for `CreationPolicy` and `UpdatePolicy` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4641
* Fix [E1010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1010) resolve `GetAtt` to SAM generated resources by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4646
* chore(deps): bump pyinstaller from 6.21.0 to 6.22.1 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4647
* docs: add inspect.software health badge by @Nayjest in https://github.com/aws-cloudformation/cfn-lint/pull/4648
* Add `AutoScalingInstanceRefresh` to the `UpdatePolicy` schema by @ktrysmt in https://github.com/aws-cloudformation/cfn-lint/pull/4656
* chore(deps): bump pyinstaller from 6.22.1 to 6.22.2 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4650
* Update CloudFormation schemas to `2026-08-28` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4637
* Fix [E3016](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3016): Reject `AutoScalingInstanceRefresh` with `AutoScalingRollingUpdate` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4661
* fix: Defer schema metadata updates until install succeeds by @Fail-Safe in https://github.com/aws-cloudformation/cfn-lint/pull/4662
* chore: Remove unused caching path from `get_url_retrieve` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4663
* Allow `GetAtt` outputs on SAM applications by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4665
* Update CloudFormation schemas to `2026-08-31` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4664

## New Contributors
* @Nayjest made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4648
* @ktrysmt made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4656
* @Fail-Safe made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4662

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.55.1...v1.56.0

### v1.55.1
## What's Changed
* chore(deps): bump setuptools from 83.0.0 to 84.0.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4630
* [E3005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3005): skip `DependsOn` validation for SAM/MODULE sub-resources by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4632
* fix(functions): allow `FindInMap` `DefaultValue` without transform by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4628
* fix(schema): retry transient network errors when downloading schemas by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4633
* Update CloudFormation schemas to `2026-08-13` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4626

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.55.0...v1.55.1

### v1.55.0
## What's Changed
* Update [E3043](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3043) for Serverless::Application by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4617
* Update [W2533](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2533) Handler/Runtime on Zip Serverless::Function by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4618
* Update [W2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2530) SnapStart support for Serverless::Function by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4616
* Update [E3724](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3724) to validate IgnoreGlobals keys by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4615
* Update [E2529](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2529) count SAM CloudWatchLogs events by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4614
* Validate `Fn::Select` negative indexes by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4622
* New rule [W3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3001) to warn for ignored SAM resource attributes by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4620
* test([W3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3001)): cover guard branches and remove dead code by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4624
* Update CloudFormation schemas to `2026-08-11` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4602

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.54.0...v1.55.0

### v1.54.0
## What's Changed
* fix(ec2): Allow FromPort/ToPort for ICMPv6 in W3687 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4600
* Remove SAM translator dependency, validate SAM templates via schemas by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4491
* Update CloudFormation schemas to `2026-08-04` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4601

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.53.3...v1.54.0

### v1.53.3
## What's Changed
* Cache `RefResolver` subschemas lookup per instance by @sir-sigurd in https://github.com/aws-cloudformation/cfn-lint/pull/4590
* chore(deps): bump pyinstaller from 6.20.0 to 6.21.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4595
* chore(deps): bump setuptools from 82.0.1 to 83.0.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4593
* fix([E3701](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3701)): Prevent false positive for `Fn::If` in `OutputArtifacts` `Name` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4596
* fix(schema): Add file locking to prevent concurrent cache corruption by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4598
* Update CloudFormation schemas to `2026-07-28` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4589

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.53.2...v1.53.3

### v1.53.2
## What's Changed
* Compute Context.module_names lazily to avoid rescan on every evolve() by @sir-sigurd in https://github.com/aws-cloudformation/cfn-lint/pull/4586
* Update CloudFormation schemas to 2026-07-23 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4583

## New Contributors
* @sir-sigurd made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4586

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.53.1...v1.53.2

### v1.53.1
## What's Changed
* Update snapshot script results file naming so that templates with sam… by @satyakigh in https://github.com/aws-cloudformation/cfn-lint/pull/4575
* fix: Don't error on `FindInMap` keys resolved from parameter defaults by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4580
* chore(deps): bump actions/setup-python from 6 to 7 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4581
* Update CloudFormation schemas to `2026-07-20` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4576

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.53.0...v1.53.1

### v1.53.0
## What's Changed
* fix: Restore pricing and AWS API scripts, fix Elasticsearch instance type enum by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4569
* Update CloudFormation schemas to 2026-07-06 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4562
* fix: Move schema cache to platform-appropriate user directory by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4571
* feat: Add version.json schema precedence and bundled fallback by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4573
* Fix shared pricing defaults by @0xTaoZ in https://github.com/aws-cloudformation/cfn-lint/pull/4572
* Update CloudFormation schemas to 2026-07-09 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4570

## New Contributors
* @0xTaoZ made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4572

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.52.1...v1.53.0

### v1.52.1
## What's Changed
* fix: Auto-download schemas when not present for pre-commit users by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4558
* Update CloudFormation schemas to 2026-06-26 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4554
* Update CloudFormation schemas to 2026-06-29 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4559

## New Contributors
* @johnanand707 made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4527

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.52.0...v1.52.1

### v1.52.0
## What's Changed
* Source schemas from enhanced-schemas repo instead of local patching by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4539
* fix: LanguageExtensions transform preserves Fn::Sub with underscore variables by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4548
* fix: Resolve false positives for dead config properties by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4550
* chore(deps): bump actions/checkout from 6 to 7 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4552
* Update CloudFormation schemas to 2026-06-22 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4549
* fix: Add static test schemas so unit tests pass without cfn-lint -u by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4553

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.51.5...v1.52.0

### v1.51.5
## What's Changed
* fix: Correct schema false positives for ElastiCache and IAM by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4540
* chore(deps): bump codecov/codecov-action from 6 to 7 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4541
* fix: Allow decimal values in Logs MetricFilter MetricValue pattern by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4542
* Update CloudFormation schemas to 2026-06-12 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4538
* fix: Make EC2::TrafficMirrorFilterRule TrafficDirection case-insensitive by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4543
* Update CloudFormation schemas to 2026-06-15 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4544

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.51.4...v1.51.5

### v1.51.4
## What's Changed
* fix: E3042 false positive when Essential is omitted from ECS containers by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4536
* Update CloudFormation schemas to `2026-06-03` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4534

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.51.3...v1.51.4

### v1.51.3
## What's Changed
* fix: Allow `ProvisionedThroughput` with 0 values when `BillingMode` is `PAY_PER_REQUEST` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4524
* Revert: S3 bucket names with uppercase should remain an error by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4528
* fix: Allow ARN format for Lambda FunctionName property by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4529
* feat: Add OpenSearch instance type validation from pricing API by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4525
* fix: Sync update_schemas_manually.py with committed manual.json files by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4530
* Update CloudFormation schemas to `2026-06-02` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4523
* fix: Update Lambda runtime lifecycle dates from AWS docs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4532

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.51.2...v1.51.3

### v1.51.2
## What's Changed
* fix: Allow `Fn::GetStackOutput` in Output Values, `Fn::Sub`, and `Fn::Base64` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4519
* feat: Add rule [E3065](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3065) for `maxUniqueItems` validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4520
* Update CloudFormation schemas to `2026-05-27` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4518
* fix: Support additional functions inside `Fn::GetAZs` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4521

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.51.1...v1.51.2

### v1.51.1
## What's Changed
* Fix Ref and GetAtt validation for MODULE sub-resources by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4510
* Fix TypeError in PipelineArtifactCounts when Provider is a Ref by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4512
* Update CloudFormation schemas to `2026-05-18` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4509
* chore(deps): bump pyinstaller from 6.19.0 to 6.20.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4500
* chore(deps): update pyyaml requirement from >5.4 to >=6.0.3 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4471
* chore(deps): update aws-sam-translator requirement from >=1.109.0 to >=1.110.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4515
* Update CloudFormation schemas to `2026-05-21` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4513
* Allow uppercase S3 bucket names, warn instead of error by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4516

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.51.0...v1.51.1

### v1.51.0
## What's Changed
* Update snapshots script and conditions yaml by @satyakigh in https://github.com/aws-cloudformation/cfn-lint/pull/4479
* feat: add rule [W1054](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1054) to warn on raw pseudo-parameter strings without Ref by @cv-dote in https://github.com/aws-cloudformation/cfn-lint/pull/4453
* feat: add rule [E3064](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3064) to validate duplicate Interface VPC Endpoint with PrivateDnsEnabled by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4492
* feat: Add support for `Fn::GetStackOutput` intrinsic function by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4495
* Fix [E3039](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3039) crash when `Fn::Transform` used at list properties by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4498
* Fix `ResultWriter` schema of step functions by @szbartnik in https://github.com/aws-cloudformation/cfn-lint/pull/4497
* Update CloudFormation schemas to `2026-05-11` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4490
* Move SSM Parameter Name prefix check from error to warning by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4501
* Fix [W3664](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3664) false positive for regional CWL principal by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4506
* Fix schema validation issues and add warning rules by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4502
* Update CloudFormation schemas to `2026-05-12` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4503
* Include usage path in [W3034](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3034) parameter range error by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4507

## New Contributors
* @satyakigh made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4479
* @cv-dote made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4453
* @szbartnik made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4497

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.50.1...v1.51.0

### v1.50.1
## What's Changed
* fix: Rule [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) false positive for boolean values with pattern by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4485
* Add python `3.14` support by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4487
* Update CloudFormation schemas to `2026-04-29` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4483
* fix: use TOML-native posargs syntax for multi-arg expansion by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4488

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.50.0...v1.50.1

### v1.50.0
## What's Changed
* feat: add rule [E3720](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3720) to validate `StorageEncrypted` is set when `KmsKeyId` is specified for non-custom engine RDS DBInstances by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4480
* feat: add rule [E3721](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3721) to validate `ReplicaMode` enum values for Oracle and Db2 engines by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4480
* feat: add rule [W3699](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3699) to warn when `ReplicaMode` is specified for non-Oracle/Db2 engines (silently ignored) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4480
* feat: add rule [W3700](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3700) to warn when EIP `Domain` has non-standard values (silently converted to `vpc`) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4480
* Add `maxUniqueItems` JSON Schema keyword for arrays where duplicates are allowed but unique count is limited by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4480
* Fix schema validation false positives for CloudWatch Alarm actions, Lambda Layers, Connect RoutingProfile, and stale smithy enums by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4480
* Update CI badge in README.md by @ScottBrenner in https://github.com/aws-cloudformation/cfn-lint/pull/4478
* Update CloudFormation schemas to `2026-04-27` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4477

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.49.3...v1.50.0

### v1.49.3
## What's Changed
* chore(deps): update `sympy` requirement from >=1.0.0 to >=1.14.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4473
* Fix [E3719](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3719) false positive when `BackupRetentionPeriod` is omitted by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4475
* Update CloudFormation schemas to `2026-04-22` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4467

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.49.2...v1.49.3

### v1.49.2
## What's Changed
* Fix [E1041](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1041) false positive: add Lambda::Function.Arn format to Lambda Alias by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4469

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.49.1...v1.49.2

### v1.49.1
## What's Changed
* Add rule [E3718](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3718) to validate `AuthorizerResultTtlInSeconds` maximum of 3600 only applies to `TOKEN` and `REQUEST` authorizers by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4444
* Add rule [W3671](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3671) to validate `Iops` is ignored for certain EBS volume types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4444
* Add rule [E3719](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3719) to validate RDS `BackupRetentionPeriod` based on instance configuration by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4444
* Fix schema false positives by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4463
* Fix [E3032](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3032) false positive on arrays with mutually exclusive conditions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4464
* Update CloudFormation schemas to `2026-04-21` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4462

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.49.0...v1.49.1

### v1.49.0
## What's Changed
* feat: add rule [E3712](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3712) to validate `TargetTrackingScaling` policy requires ASG `MaxSize` greater than `MinSize` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4444
* feat: add rule [E3713](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3713) to validate Fargate ECS services use supported log drivers by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4444
* feat: add rule [E3714](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3714) to validate LaunchTemplate SecurityGroup and Subnet are in the same VPC by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4444
* feat: add rule [E3711](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3711) to validate `ListenerRule` target group protocol is not `GENEVE` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4444
* feat: add rule [E3715](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3715) to validate `VirtualName` uses ephemeral device format when Ebs is absent by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4456
* feat: add rule [W3698](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3698) to warn `VirtualName` is ignored when Ebs is specified by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4456
* feat: add rule [E3716](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3716) to validate Lambda layer ARN length based on region by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4444
* Expand format keyword coverage for additional AWS services by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4442
* Add missing resource types to `_all_property_types` for GetAtt by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4443
* Fix Lambda `FunctionName` maxLength from 140 to 64 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4448
* Fix false positive [E3062](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3062) when `EngineVersion` is unquoted float by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4454
* fix: condition CNF explosion for templates with nested condition references by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4455
* Fix smithy script to check exceptions for pattern constraints by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4451
* Skip `me-south-1` during schema update due to endpoint timeout by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4449
* chore(deps): restrict to Python 3.13 by @adrianmace in https://github.com/aws-cloudformation/cfn-lint/pull/4452
* chore(deps): bump softprops/action-gh-release from 2 to 3 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4457
* Update CloudFormation schemas to `2026-04-20` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4450

## New Contributors
* @adrianmace made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4452

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.48.1...v1.49.0

### v1.48.1
## What's Changed
* fix: Timestream lifecycle patches to exclude InfluxDB resources by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4437
* Add `Publish` to smithy action prefixes for LayerVersion validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4438
* Update CloudFormation schemas to `2026-03-31` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4434

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.48.0...v1.48.1

### v1.48.0
## What's Changed
* feat: add rule [E3697](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3697) to validate Lambda env var 4KB size limit by @raajheshkannaa in https://github.com/aws-cloudformation/cfn-lint/pull/4405
* Require `VpcConfig` when `FileSystemConfigs` is specified on Lambda Function by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4408
* Freeze date in tests for deterministic runtime deprecation results by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4409
* feat: add rule [E3530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3530) to validate `AssumeRolePolicyDocument` principal ARNs by @raajheshkannaa in https://github.com/aws-cloudformation/cfn-lint/pull/4410
* Add [W1053](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1053): Warn on dynamic references with spaces by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4412
* Fix max recursion crash when `cfnlintrc` has `non_zero_exit_code` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4414
* Fix deployment file template path resolution from CWD by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4415
* Fix maintenance workflow to update requirements/base.txt by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4416
* Add `enum` validation for predictive scaling predefined metric types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4417
* Add JSONPath pattern validation for Step Functions state machine by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4419
* Fix ForEach transform resolving functions in `Fn::If` condition name by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4418
* Fix [E2533](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2533) not reporting deprecated runtimes from `AllowedValues` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4421
* Add `graph()` function to `cfnlint.api` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4422
* feat: add rule [E3706](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3706) to validate AutoScaling MaxSize is greater than or equal to
MinSize by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4424
* feat: add schema patch to enforce Lambda Layers maxItems of 5 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4424
* feat: add schema patch to validate CloudWatch `AlarmName` has no leading/trailing whitespace by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4424
* feat: add schema patch for `uniqueKeys` on AutoScaling LaunchTemplate Overrides to prevent duplicate instance types by @kddejong in https://github.com/aws-cloudformation/cfn-lint
/pull/4424
* feat: add cfnGather JSON Schema keyword for cross-resource property validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* feat: add rule [E3699](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3699) to validate API Gateway Method and Authorizer use the same RestApi
by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* feat: add rule [E3708](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3708) to validate API Gateway Method AuthorizationType matches Authorizer
Type by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* feat: add rule [E3698](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3698) to validate API Gateway Stage and Deployment use the same RestApi by
@kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* feat: add rule [E3705](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3705) to validate SQS FIFO queue EventSourceMapping BatchSize is at most
10 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* feat: add rule [W3664](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3664) to validate Lambda Permission Principal matches SourceArn resource
type by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* feat: add rule [E3707](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3707) to validate RDS DBInstance Engine matches DBCluster Engine by @
kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* feat: add rule [E3709](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3709) to validate RDS DBInstance StorageEncrypted matches DBCluster by @
kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* feat: add rule [W3694](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3694) to validate SNS Subscription Endpoint matches Protocol by @kddejong
in https://github.com/aws-cloudformation/cfn-lint/pull/4393
* Add RDS DBCluster `MasterUsername` validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4425
* feat: add rule [E3710](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3710) to error on resource types from fully shut down AWS services by @
kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4423
* feat: add rule [W3696](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3696) to warn on resource types from sunsetting AWS services by @kddejong
in https://github.com/aws-cloudformation/cfn-lint/pull/4423
* feat: add rule [W3697](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3697) to warn on resource types from AWS services in maintenance mode by @
kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4423
* fix: add required to `cfnGather` if/then schemas to prevent vacuous matches by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4426
* chore(deps): bump codecov/codecov-action from 5 to 6 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4432
* Remove PyPI API token by @meeuw in https://github.com/aws-cloudformation/cfn-lint/pull/4431
* Update CloudFormation schemas to `2026-03-31` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4411

## New Contributors
* @raajheshkannaa made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4405

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.47.1...v1.48.0

### v1.47.1
## What's Changed
* Fix [E3063](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3677) false positive when Code is a string (aws-cli pattern) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4399
* Cap resolve_value permutations to prevent exponential blowup by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4394
* Fix: maintenance guardduty policy by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4400
* Add `EngineVersion` of `8.0.0` to DocDB Cluster by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4401
* Support multi-attribute composite keys in DynamoDB GSI KeySchema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4402
* Allow JSONata string expressions for Arguments in Step Functions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4403
* Update CloudFormation schemas to `2026-03-24` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4404

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.47.0...v1.47.1

### v1.47.0
## What's Changed
* Remove Python 3.9 support (EOL October 2025) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4383
* feat: add region filtering to --update-specs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4382
* Add unknown validation state for intrinsic functions in composite validators by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4384
* Update CloudFormation schemas to `2026-03-10` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4381
* Fix/skip resolve unconstrained schema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4388
* chore(deps): bump setuptools from 82.0.0 to 82.0.1 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4385
* Update CloudFormation schemas to `2026-03-13` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4386

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.46.0...v1.47.0

### v1.46.0
## What's Changed
* Add rule [E3063](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3063) to validate GuardDuty Detector property exclusivity by @JuanHPassos in https://github.com/aws-cloudformation/cfn-lint/pull/4364
* Update CloudFormation schemas to `2026-03-02` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4375

## New Contributors
* @JuanHPassos made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4364

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.45.0...v1.46.0

### v1.45.0
## What's Changed
* chore(deps): bump setuptools from `80.10.2` to `82.0.0` in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4366
* Add rule [E3685](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3685) to validate container image functions cannot use `Handler`, `Runtime`, or `Layers` by @chrisqm-dev in https://github.com/aws-cloudformation/cfn-lint/pull/4372
* Add rule [E3696](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3696) to validate `LogLevel` is not supported when `LogFormat` is set to `Text` by @chrisqm-dev in https://github.com/aws-cloudformation/cfn-lint/pull/4372
* chore(deps): bump pyinstaller from `6.18.0` to `6.19.0` in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4370
* Pin cfn-lint version to `1.44.0` in Dockerfile by @rchildress87 in https://github.com/aws-cloudformation/cfn-lint/pull/4365
* Fix [E3009](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3009) false positive for `Fn::Transform` in additional properties by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4368
* Accept any SSM parameter and List types with warning for undocumented types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4361
* Update CloudFormation schemas to `2026-02-23` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4362

## New Contributors
* @chrisqm-dev made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4372
* @rchildress87 made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4365

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.44.0...v1.45.0

### v1.44.0
## What's Changed
* Add [E3704](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3704): Enforce TransitEncryptionEnabled for Valkey ReplicationGroups by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4353
* Add in more .kiro files for steering and agents by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4354
* Migrate schema patches from botocore to AWS Smithy models by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4355
* chore(deps): bump setuptools from 80.9.0 to 80.10.2 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4350
* Update tox configurations and use tox in gha by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4356
* update setuptools in pyproject.toml by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4357
* Update CloudFormation schemas to 2026-02-03 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4347
* Update CloudFormation schemas to 2026-02-05 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4358

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.43.4...v1.44.0

### v1.43.4
## What's Changed
* Fix update specs in quick succession failing the command by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4339
* Update CloudFormation schemas to 2026-01-21 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4338
* Update [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) to support Seconds as JSONata in Wait by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4343
* Update [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) to have Choices support Comment by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4344

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.43.3...v1.43.4

### v1.43.3
## What's Changed
* Update Lambda runtime lifecycle data with latest AWS runtimes by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4335
* chore(deps): bump pyinstaller from 6.17.0 to 6.18.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4336
* Update CloudFormation schemas to 2026-01-15 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4333

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.43.2...v1.43.3

### v1.43.2
## What's Changed
* Update CloudFormation schemas to 2026-01-05 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4329

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.43.1...v1.43.2

### v1.43.1
## What's Changed
* SecurityGroupIds can take a name from a default VPC by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4324
* add permissions to github actions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4327
* Update CloudFormation schemas to 2025-12-18 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4325

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.43.0...v1.43.1

### v1.43.0
## What's Changed
* Add `us-isob-west-1` region by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4318
* Refactor: Deduplicate schemas using hash-based storage by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4319
* Update step function schema to allow `Output` in `Succeeed` state by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4320
* Update CloudFormation schemas to `2025-12-11` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4317
* Update CloudFormation schemas to `2025-12-15` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4321
* chore(deps): bump peter-evans/create-pull-request from 7 to 8 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4322

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.42.1...v1.43.0

### v1.42.1
## What's Changed
* Fix rule [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) Step Functions StartAt path resolution in Parallel branches by @tyukei in https://github.com/aws-cloudformation/cfn-lint/pull/4313
* Fix rule [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) Step Functions Map Iterator validation crash in StateMachineDefinition by @tyukei in https://github.com/aws-cloudformation/cfn-lint/pull/4308
* Update CloudFormation schemas to `2025-12-08` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4305

## New Contributors
* @tyukei made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4308

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.42.0...v1.42.1

### v1.42.0
## What's Changed
* chore(deps): bump actions/checkout from 5 to 6 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4299
* .cfnlintrc config errors are returned as E0003 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4300
* New rules for RDS EOL by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4302
* Update supported Python versions by @meeuw in https://github.com/aws-cloudformation/cfn-lint/pull/4266
* State Machine: Implement check & Unit Tests for "StartAt" by @r-heimann in https://github.com/aws-cloudformation/cfn-lint/pull/4264
* Update CloudFormation schemas to 2025-11-30 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4295
* chore(deps): bump pyinstaller from 6.16.0 to 6.17.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4301

## New Contributors
* @meeuw made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4266

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.41.0...v1.41.1

### v1.41.0
## What's Changed

* Update rule [E3006](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3006) to fail on bad serverless resource types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4278
* Validate resource `Properties` type by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4279
* Update github actions python version by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4288
* Add upcoming Europe Sovereign Region by @valerena in https://github.com/aws-cloudformation/cfn-lint/pull/4286
* Update CloudFormation schemas to `2025-11-18` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4290

## New Contributors

* @valerena made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4286

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.40.4...v1.41.0

### v1.40.4
## What's Changed
* Patch boto process to cover shap mismatch boto to schema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4275
* Update CloudFormation schemas to `2025-10-31` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4270

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.40.3...v1.40.4

### v1.40.3
## What's Changed
* Update CloudFormation schemas to `2025-10-27` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4261

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.40.2...v1.40.3

### v1.40.2
## What's Changed
* Update the `UpdatePolicy` schema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4257
* Update gitsync schema parameter types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4258
* State Machine Unit Test: Fix another StartAt typo by @r-heimann in https://github.com/aws-cloudformation/cfn-lint/pull/4260
* Update CloudFormation schemas to `2025-10-13` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4259

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.40.1...v1.40.2

### v1.40.1
## What's Changed
* Update `nodejs18.x` lifecycle dates in `LmbdRuntimeLifecycle.json` to match official AWS Docs by @cullancarey in https://github.com/aws-cloudformation/cfn-lint/pull/4250
* Update integration tests by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4252
* State Machine Unit Test: Fix `StartAt` typo by @r-heimann in https://github.com/aws-cloudformation/cfn-lint/pull/4251
* Update CloudFormation schemas to `2025-10-09` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4248
* Remove format patching for Cloud9 `ImageId` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4255

## New Contributors
* @cullancarey made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4250
* @r-heimann made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4251

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.40.0...v1.40.1

### v1.40.0
## What's Changed
* increase sqs MaximumMessageSize maximum value by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4242
* chore(deps): bump actions/setup-python from 5 to 6 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4243
* chore(deps): bump pyinstaller from 6.15.0 to 6.16.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4244
* Migrate from MarkedLoader to (C)SafeLoader by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4246
* Update CloudFormation schemas to 2025-09-29 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4245

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.39.1...v1.40.0

### v1.39.1
## What's Changed
* Remove rule `E3056` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4230
* Update CloudFormation schemas to `2025-08-26` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4226
* Reformat format keyword in some json files by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4232
* Update StateMachine map to support legacy `Iterator` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4231
* Add output to Statemachine choice by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4233
* Update SAM transform URI replacement to allow `Fn::If` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4234
* SAM transform comma lists to array by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4235
* Update [I3510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3510) to skip dynamic references by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4236

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.39.0...v1.39.1

### v1.39.0
## What's Changed
* Optimize rule filtering performance by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4222
* Improved handling of directories for --list-templates by @gbudge in https://github.com/aws-cloudformation/cfn-lint/pull/4220
* chore(deps): bump actions/checkout from 4 to 5 by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4224
* Update CloudFormation schemas to `2025-08-18` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4217

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.38.3...v1.39.0

### v1.38.3
## What's Changed
* Update CloudFormation schemas to `2025-08-12` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4212

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.38.2...v1.38.3

### v1.38.2
## What's Changed
* Fix unit testing with lambda EOL date changes by @gbudge in https://github.com/aws-cloudformation/cfn-lint/pull/4208
* Remove `AmazonGuardDutyFullAccess` from ManagedPolicies by @syldyer in https://github.com/aws-cloudformation/cfn-lint/pull/4209
* chore(deps): bump pyinstaller from 6.14.2 to 6.15.0 in /requirements by @dependabot[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4211
* Update `CreationPolicy` `StartFleet` type by @syldyer in https://github.com/aws-cloudformation/cfn-lint/pull/4210
* Update CloudFormation schemas to `2025-08-04` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4204

## New Contributors
* @syldyer made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4209

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.38.1...v1.38.2

### v1.38.1
## What's Changed
* Add `--list-templates` advanced / debugging parameter by @gbudge in https://github.com/aws-cloudformation/cfn-lint/pull/4195
* Add to context to allow exceptions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4197
* Update CloudFormation schemas to `2025-07-30` by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4190

## New Contributors
* @gbudge made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4195

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.38.0...v1.38.1

### v1.38.0
## What's Changed
* Improve condition processing by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4187
* Update CloudFormation schemas to 2025-07-14 by @github-actions[bot] in https://github.com/aws-cloudformation/cfn-lint/pull/4181

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.37.2...v1.38.0

### v1.37.2
## What's Changed
* Fix template check when using cli by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4183

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.37.1...v1.37.2

### v1.37.1
## What's Changed
* Create API for just taking a config by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4177
* chore(deps): bump pyinstaller from 6.14.1 to 6.14.2 in /requirements by @dependabot in https://github.com/aws-cloudformation/cfn-lint/pull/4179
* Update CloudFormation schemas to `2025-07-07` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4176

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.37.0...v1.37.1

### v1.37.0
## What's Changed
* Update CloudFormation schemas to 2025-06-30 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4173
* Validate deployment files by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3884

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.36.1...v1.37.0

### v1.36.1
## What's Changed
* Allow `*` for resource partition by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4168
* Update regex dynamic ref for ssm by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4170
* Update CloudFormation schemas to `2025-06-19` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4165

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.36.0...v1.36.1

### v1.36.0
## What's Changed
* Don't decode when `TemplateURL` is dynamic reference by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4156
* Break out requirements into separate files by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4158
* chore(deps): bump pyinstaller from 6.13.0 to 6.14.0 in /requirements by @dependabot in https://github.com/aws-cloudformation/cfn-lint/pull/4160
* chore(deps): bump pyinstaller from 6.14.0 to 6.14.1 in /requirements by @dependabot in https://github.com/aws-cloudformation/cfn-lint/pull/4161
* Better logic of FindInMap resolution when ref isn't resolved by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4162
* chore(deps): bump setuptools from 80.8.0 to 80.9.0 in /requirements by @dependabot in https://github.com/aws-cloudformation/cfn-lint/pull/4159
* Update CloudFormation schemas to 2025-06-11 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4155
* Create an API for linting a file by path by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4163

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.35.4...v1.36.0

### v1.35.4
## What's Changed
* Update CloudFormation schemas to `2025-06-02` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4148

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.35.3...v1.35.4

### v1.35.3
## What's Changed
* Undo change [4138](https://github.com/aws-cloudformation/cfn-lint/pull/4138) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4149

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.35.2...v1.35.3

### v1.35.2
## What's Changed
* Stdin overrides `.cfnlintrc` when determining templates by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4138
* Add in more custom schema information to the docs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4141
* Fix outdated GitHub source URLs by @leinardi in https://github.com/aws-cloudformation/cfn-lint/pull/4143
* Update CloudFormation schemas to `2025-05-21` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4142

## New Contributors
* @leinardi made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4143

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.35.1...v1.35.2

### v1.35.1
## What's Changed
* Gracefully exit of a override schema patch fails by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4134
* Allow for `Fn::Transform` with other properties by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4137
* Update CloudFormation schemas to `2025-05-07` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4132

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.35.0...v1.35.1

### v1.35.0
## What's Changed
* Make intrinsic functions configurable by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4129
* Add `Assign` to `Jsonata` choices by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4130
* Create a schema manager for non resource schemas by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4131
* Update CloudFormation schemas to `2025-05-06` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4124

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.34.2...v1.35.0

### v1.34.2
## What's Changed
* Unschedule v0 maintenance work by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4120
* Add in `anyOf` for properties that are ipv4 and ipv6 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4122
* Update CloudFormation schemas to `2025-04-24` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4118

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.34.1...1.34.2

### v1.34.1
## What's Changed
* Fix property restrictions when using lambda by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4111
* Update context when resolving IFs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4116
* Update CloudFormation schemas to `2025-04-21` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4110

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.34.0...v1.34.1

### v1.34.0
## What's Changed
* Fix Cidr type in `AWS::EC2::IPAMPool` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4101
* Allow `Fn::GetAtt` to an object when using short form by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4102
* Add isolated regions by @Vandita2020 in https://github.com/aws-cloudformation/cfn-lint/pull/4103
* Keep resolution errors to the fn by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4106
* Update CloudFormation schemas to `2025-04-16` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4105

## New Contributors
* @Vandita2020 made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/4103

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.33.2...v1.34.0

### v1.33.2
## What's Changed
* Switch [E3683](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3683) to [E3684](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3684) for health check protocol by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4094
* Add `Items` to map function in state machine definition by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4097

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.33.1...v1.33.2

### v1.33.1
## What's Changed
* Case insensitive pattern for `AWS::SSM::Parameter` `Name` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4090
* Fix context handling `None` for filename by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4091

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.33.0...v1.33.1

### v1.33.0
## What's Changed
* New rule [E3062](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3062) to validate `DBInstanceClass` against Engine by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4080
* Several state mach schema improvements by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4081
* New rule [E3681](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3681) to validate `AWS::ElasticLoadBalancingV2::TargetGroup` `TargetType` property restrictions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4082
* New rule [E3683](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3683) to validate `AWS::ElasticLoadBalancingV2::TargetGroup` `Protocol` property restrictions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4082
* Allow for /example in SSM Param Name by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4086
* Update CloudFormation schemas to `2025-04-08` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4083

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.32.4...v1.33.0

### v1.32.4
## What's Changed
* Update to [PEP 639](https://peps.python.org/pep-0639/) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4067
* `StorageEncrypted` can be used on aurora `AWS::RDS::DBInstance` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4069
* Update CloudFormation schemas to `2025-04-04` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4064

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.32.3...v1.32.4

### v1.32.3
## What's Changed
* Add an additional `+` for `AWS::SSM::Parameter` `Name` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4062

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.32.2...v1.32.3

### v1.32.2
## What's Changed
* Add `Assign` into `Choice` for state machines by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4054
* Create a `pattern` for a `AWS::SSM::Parameter` `Name` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4055
* Fix SAM transform to validate that `Properties` is a dict by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4057
* Update CloudFormation schemas to `2025-04-02` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4052

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.32.1...v1.32.2

### v1.32.1
## What's Changed
* Change state machine schema based on query language by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4045
* Commonize how SAM transform checks are done by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4043
* Update CloudFormation schemas to `2025-03-24` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4046
* Deal with JSONata differences in choices by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4051

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.32.0...v1.32.1

### v1.32.0
## What's Changed
* Update IAM Resource policy pattern by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4040
* Update rule [W3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3037) to limit services and actions when using a resource policy by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4040
* Add rule [E3514](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3514) to validate resource policy resource ARNs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4040
* Update CloudFormation schemas to `2025-03-20` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4021
* Change transform check in [W3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3037) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4041

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.31.3...v1.32.0

### v1.31.3
## What's Changed
* Update [I3510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3510) to lower case resource names by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4038

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.31.2...v1.31.3

### v1.31.2
## What's Changed
* Update [I3510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3510) to only validate at least one resource is matched by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4032

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.31.1...v1.31.2

### v1.31.1
## What's Changed
* Update [I3510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3510) to not fail on resources that start with asterisk by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4029
* Fix merge for yaml parsing by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4028
* Add rule [W1100](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1100) to validate if using YAML merge which requires the AWS cli to deploy by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4028

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.31.0...v1.31.1

### v1.31.0
## What's Changed
* Update CloudFormation schemas to `2025-03-17` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/4004
* New rule [I3510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3510) to validate action and resources match by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4019
* Update [W3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3037) to skip non strings by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4023
* Update [I3510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3510) to not alert on asterisk resources by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4024
* Update [W3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3037) to use regex when `?` or `*` in action by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4026

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.30.0...v1.31.0

### v1.30.0
## What's Changed
* Allow conditions in foreach by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4009
* Allow `_` in condition names by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4008
* Remove experimental from [W3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3037) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3680
* Add in `pattern` for CodePipeline action names by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4012
* Support GetAtts for nested stacks and outputs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4011
* Add rule [I2003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I2003) to validate `AllowedPattern` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4013
* Validate identity base SIDs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4016

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.29.1...v1.30.0

### v1.29.1
## What's Changed
* Update CloudFormation schemas to `2025-03-10` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3999
* Update [E3701](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3701) to keep artifact names uniquely by the resource name by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4002

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.29.0...v1.29.1

### v1.29.0
## What's Changed
* Add rule [W3660](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3660) to validate mixing API body definitions in `AWS::ApiGateway::*` resources by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3989
* Add rule [E3505](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3505) to validate  timeouts when connection `AWS::Lambda::Function` and `AWS::SQS::Queue` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3990
* Add rule [E3636](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3636) to validate `AWS::CodeBuild::Project` s3 locations by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3991
* Add rule [E3061](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3061) to validate `AWS::S3::Bucket` tiering configurations by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3994
* Deprecate [E2540](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2540) for new v1 version rules by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3993
* Deprecate [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) for new v1 version rules by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3993
* Add rule [E3700](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3700) to validate `AWS::CodePipeline::Pipeline` `Source` actions are only in the first stage by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3993
* Add rule [E3701](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3701) to validate `AWS::CodePipeline::Pipeline` artifact names shared between `InputArtifacts` and `OutputArtifacts` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3993
* Add rule [E3702](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3702) to validate `AWS::CodePipeline::Pipeline` counts for `InputArtifacts`, `OutputArtifacts` based on action type by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3993
* Add rule [E3703](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3703) to validate `AWS::CodePipeline::Pipeline` configuration of an action by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3993
* Additional general schema updates to complete the rest of the validation in rules E2540 and E2541 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3993
* Update CloudFormation schemas to `2025-03-07` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3988
* Add `Condition` to `Choice` in state machine by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/4000

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.28.0...v1.29.0

### v1.28.0
## What's Changed
* Add `uniqueKeys` for `Sid` in IAM policies by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3982
* Create ipv4 and ipv6 network formats by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3981
* Add rule [E3059](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3059) to validate if `AWS::EC2::Subnet` CIDRs are in a `AWS::EC2::VPC` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3985
* Add rule [E3060](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3060) to validate if `AWS::EC2::Subnet` CIDRs overlap with each other by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3985
* Update CloudFormation schemas to `2025-03-04` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3980

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.27.0...v1.28.0

### v1.27.0
## What's Changed
* Provide configuration for exceptions to [E3019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3019) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3972
* Deprecate py3.8 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3975
* Update lambda eol dates by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3977
* Update CloudFormation schemas to `2025-02-28` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3967
* Support major version for aurora-postgresql by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3978

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.26.1...v1.27.0

### v1.26.1
## What's Changed
* Switch EC2 subnet `requiredXor` to `requiredOr` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3970

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.26.0...v1.26.1

### v1.26.0
## What's Changed
* Update [I1022](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I1022) to allow functions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3961
* Update CloudFormation schemas to `2025-02-24` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3960
* Add rule [W1051](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1051) to validate if dynamic reference when ARN by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3962
* Ignore custom resource Ref by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3965
* Update custom resource schema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3966
* Fix EC2 Subnet allowing ipv6 only by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3969

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.25.1...v1.26.0

### v1.25.1
## What's Changed
* No maximum number of `Conditions` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3958
* Update CloudFormation schemas to `2025-02-13` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3956

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.25.0...v1.25.1

### v1.25.0
## What's Changed
* Don't do boto work on the `AWS::CloudFormation::Stack` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3951
* Add rule [E3501](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3501) to validate AWS::SQS::Queue properties based on the queue type by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3952
* Add rule [E3502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3502) to validate AWS::SQS::Queue DLQ types match by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3952
* Add `TRUE` to list of strings that can be boolean true by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3953
* Allow asterisks for rule [I3042](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3042) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3954
* Update CloudFormation schemas to `2025-02-11` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3948

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.24.0...v1.25.0

### v1.24.0
## What's Changed
* Cleanup boto patching and include min/max by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3939
* Fix `format` error messaging when no pattern by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3943
* Update CloudFormation schemas to `2025-02-04` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3945

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.23.1...v1.24.0

### v1.23.1
## What's Changed
* Put in fixes for ECS `LogDriver` configs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3937
* Update CloudFormation schemas to `2025-01-30` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3936
* Backwards compatibility `format` comparing by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3940

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.23.0...v1.23.1

### v1.23.0
## What's Changed
* Add rule [E1041](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1041) to validate `Ref` format by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3914
* Update rule [E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015) to have the `Default` value be a `str` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3931
* Update CloudFormation schemas to `2025-01-29` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3929

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.22.7...v1.23.0

### v1.22.7
## What's Changed
* Allow `Fn::Transform` alongside keys in mappings by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3920
* Remove Sagemaker domain patch and run update specs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3922
* Update CloudFormation schemas to `2025-01-23` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3917

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.22.6...v1.22.7

### v1.22.6
## What's Changed
* Fix resolver logic for better context logic by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3915
* Update CloudFormation schemas to `2025-01-16` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3913

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.22.5...v1.22.6

### v1.22.5
## What's Changed
* Patch out bad types in DMS DataProvider by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3905
* Improve join performance by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3906
* Only replace parameter values in Resources by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3908
* Add JSONata to state machine definitions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3909
* Update scripts to have better region support by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3910
* Update CloudFormation schemas to 2025-01-14 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3904

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.22.4...v1.22.5

### v1.22.4
## What's Changed
* Add `ap-southeast-7` `Asia Pacific (Thailand)` Region by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3897
* Allow for debug in `.cfnlintrc` file by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3898
* Don't fail when ignore templates is empty or not findable by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3900
* Update CloudFormation schemas to `2025-01-09` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3901

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.22.3...v1.22.4

### v1.22.3
## What's Changed
* `SnapStart` is okay with new python dotnet by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3890
* Update CloudFormation schemas to `2024-12-30` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3883

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.22.2...v1.22.3

### v1.22.2
## What's Changed
* Update regex for FnSub by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3878
* Update fargate cpu memory schema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3880
* Update CloudFormation schemas to 2024-12-16 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3877

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.22.1...v1.22.2

### v1.22.1
## What's Changed
* Add `pattern` for SNS `TopicName` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3869
* Don't replace `Default` values in `SAM` when SSM parameter by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3874
* Update CloudFormation schemas to `2024-12-12` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3868
* Dont guess at mappings when values are static in language extension transform by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3875

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.22.0...v1.22.1

### v1.22.0
## What's Changed
* Replace parameters when both transforms are used by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3861
* Fix returning `None` from `Fn::FindInMap` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3866
* Switch back to raising bad path errors by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3862
* Update CloudFormation schemas to `2024-12-10` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3863

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.21.0...v1.22.0

### v1.21.0
## What's Changed
* Pass parameters to `ForEachCollection` processing by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3854
* Update rule [W8003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W8003) to include always false by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3855
* Skip `Fn::FindInMap` resolution when hitting a `Fn::Sub` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3856
* Add `Assign` to appropriate state machine options by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3859
* Update CloudFormation schemas to `2024-12-09` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3853

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.20.2...v1.21.0

### v1.20.2
## What's Changed
* Add SES exception for boto `MatchingEventTypes` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3843
* Allow for major versions for `postgres` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3850
* Update CloudFormation schemas to `2024-12-02` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3844

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.20.1...v1.20.2

### v1.20.1
## What's Changed
* Update CloudFormation schemas to 2024-11-23 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3832
* Add `nodejs22.x` to `AWS::Lambda::Function` `Runtime` enum by @JamesKyburz in https://github.com/aws-cloudformation/cfn-lint/pull/3841
* Add `maxItems` for `PathPatternConfig` in `AWS::ElasticLoadBalancingV2::ListenerRule` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3835

## New Contributors
* @JamesKyburz made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/3841

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.20.0...v1.20.1

### v1.20.0
## What's Changed
* Update CloudFormation schemas to `2024-11-18` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3828
* Update error messagings from json schema by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3798
* Create rule [E3695](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3695) to validate cache cluster engines by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3824

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.19.0...v1.20.0

### v1.19.0
## What's Changed
* Update CloudFormation schemas to `2024-11-07` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3811
* Fix [E3006](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3006) when both True and False are returned from `build_scenerios_on_region` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3813
* Fix an issue when printing the graph overwriting the graph by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3814
* Update [E1010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1010) lang ext function support by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3817
* Increase logic of boto automation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3818
* Allow `cloudfront` to be used in ARNs for account ID by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3821

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.18.4...v1.19.0

### v1.18.4
## What's Changed
* Add `AutoRetryLimit` for `AWS::CodeBuild::Project` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3809
* Fix validating min/maxLength whena property has an array for keyword `type` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3805
* Update CloudFormation schemas to `2024-11-01` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3807

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.18.3...v1.18.4

### v1.18.3
## What's Changed
* Enhanced monitoring can be configured on aurora clusters by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3801
* Update CloudFormation schemas to `2024-10-30` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3799

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.18.2...v1.18.3

### v1.18.2
## What's Changed
* Update more tests for condition keys by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3781
* Update `Fn::FindInMap` resolver to handle `Ref` to psedueparams by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3785
* Create a new jsonschema keyword `enumCaseInsensitive` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3789
* Trim comma delimited lists for context by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3790
* Update [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to support `Definition` in exceptions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3792
* Allow `5.7`/`8.0` for DB Engine Version by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3796
* Update CloudFormation schemas to `2024-10-28` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3795

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.18.1...v1.18.2

### v1.18.1
## What's Changed
* Fix policy schema condition key patterns by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3779

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.18.0...v1.18.1

### v1.18.0
## What's Changed
* Add `additionalProperties` false to IAM conditions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3767
* Update [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) to handle substitutions in rule by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3768
* Update [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) to skip state machine validation when using a function by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3770
* Add `^.*$` to exceptions for boto pattern detection by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3772
* Bump `docker/library/python` from `3.12-alpine3.20` to `3.13-alpine3.20` by @dependabot in https://github.com/aws-cloudformation/cfn-lint/pull/3773
* Expand boto auto detection to include sub properties by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3763
* Update CloudFormation schemas to `2024-10-21` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3758
* Add logic for `AWS::EC2::Subnet.Id` format by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3761

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.17.2...v1.18.0

### v1.17.2
## What's Changed
* Update language extensions `Fn::ForEach` for empty lists by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3764
* Support Python 3.13 by @michael-k in https://github.com/aws-cloudformation/cfn-lint/pull/3765

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.17.1...v1.17.2

### v1.17.1
## What's Changed
* Make an exception for DocDB Cluster Port return type by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3759

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.17.0...v1.17.1

### v1.17.0
## What's Changed
* Update test results for `py3.8` deprecation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3745
* Add automation to creating boto patches by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3742
* Update `Dockerfile` image location to ECR by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3746
* Dynamically determine Account ID during transform by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3749
* Update graph labels by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3752
* Update lambda lifecycle runtimes by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3753
* Update `HealthCheckType` enum for `AWS::AutoScaling::AutoScalingGroup` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3755
* Update CloudFormation schemas to `2024-10-17` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3748

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.16.1...v1.17.0

### v1.16.1
## What's Changed
* Move `requireXor` to `SpotFleetRequestConfigData` by @stevengubler in https://github.com/aws-cloudformation/cfn-lint/pull/3737
* Update CloudFormation schemas to `2024-10-10` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3736

## New Contributors
* @stevengubler made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/3737

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.16.0...v1.16.1

### v1.16.0
## What's Changed
* Switch SAM validation [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) to use pre-transform by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3726
* Bring back stateful resources json by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3728
* Update GetAtt type checking by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3731
* Add `MinActiveInstancesPercent` to `AutoScalingRollingUpdate` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3733
* Update CloudFormation schemas to `2024-10-03` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3732 and https://github.com/aws-cloudformation/cfn-lint/pull/3723
* Update `requiredXor` for Vpc and Subnets by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3734

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.15.2...v1.15.3

### v1.15.2
## What's Changed
* Exception for lambda authorizer uri by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3720
* Update CloudFormation schemas to 2024-09-30 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3709

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.15.1...v1.15.2

### v1.15.1
## What's Changed
* Switch FN support inside Rules by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3712
* Add equal vars for Rules to cnf building by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3714

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.15.0...v1.15.1

### v1.15.0
## What's Changed
* Update state machine to support `StringMatches` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3705
* Add rules for `Rules` section by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3703
* Allow for secretsmanager dynamic refs in `Parameter` defaults by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3707
* Update CloudFormation schemas to `2024-09-23` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3702

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.14.2...v1.15.0

### v1.14.2
## What's Changed
* Move KMS validation for `SSESpecification` on Tables by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3700
* Update CloudFormation schemas to `2024-09-19` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3698

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.14.1...v1.14.2

### v1.14.1
## What's Changed
* Add [W3693](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3693) for aurora cluster properties by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3695
* Update ARN AWS regex in [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3696
* Update CloudFormation schemas to `2024-09-17` by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3692

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.14.0...v1.14.1

### v1.14.0
## What's Changed
* Cloud9 ImageIds can be an alias by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3679
* Exceptions for hardcoded authorizer uri in I3042 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3684
* Associate[CarrierIpAddress|PublicIpAddress] not with `NetworkInterfaceId` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3685
* Escape pattern matching when using SAM and SSM parameter default value by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3686
* Switch event rule `requiredXor` to `requiredOr` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3688
* Bump peter-evans/create-pull-request from 6 to 7 by @dependabot in https://github.com/aws-cloudformation/cfn-lint/pull/3689
* Bump pypa/gh-action-pip-audit from 1.0.8 to 1.1.0 by @dependabot in https://github.com/aws-cloudformation/cfn-lint/pull/3690

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.13.0...v1.14.0

### v1.13.0
## What's Changed
* Add rule [E3674](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3674) to validate instance `PrivateIpAddress` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3657
* Update schemas to not allow `Ipv6Addresses` and  `Ipv6AddressCount` on `AWS::EC2::NetworkInterface` together by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3656
* Update [E3044](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3044) to allow `EXTERNAL` to not have `REPLICA` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3670
* Add rule [E3056](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3056) to validate `HealthCheckGracePeriodSeconds` on `AWS::ECS::Service` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3671
* Update CloudFormation schemas to 2024-09-09 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3647
* Fail gracefully if no templates match wildcard by @thecodingsysadmin in https://github.com/aws-cloudformation/cfn-lint/pull/3603

## New Contributors
* @thecodingsysadmin made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/3603

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.12.4...v1.13.0

### v1.12.4
## What's Changed
* Return Symbol instead of None on Fn::Equals logic by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3663
* Remove handlers and tagging/permissions from specs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3661

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.12.3...v1.12.4

### v1.12.3
## What's Changed
* Allow for patch in place by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3649
* Add integration tests for AZ schema changes by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3655
* Better support for rule Equals when static by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3659

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.12.2...v1.12.3

### v1.12.2
## What's Changed
* Don't resolve pseudoparams in findinmap by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3653

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.12.1...v1.12.2

### v1.12.1
## What's Changed
* Undo https://github.com/aws-cloudformation/cfn-lint/pull/3639 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3650

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.12.0...v1.12.1

### v1.12.0
## What's Changed
* GetAtts to array returns a string by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3639
* Add Condition logic for template Rules by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3634
* Another fix to pretty printer by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3641
* Add ap-southeast-5 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3624
* Bring back better findinmap resolution by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3579
* Prevent infinite loops in conditions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3645
* Update CloudFormation schemas to 2024-09-03 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3644

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.11.1...v1.12.0

### v1.11.1
## What's Changed
* Fix an issue with `dict_node` `get` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3628
* Add params to findinmap value by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3629
* Allow `Fn::Length` in `Fn::Select` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3633
* Allow resource version to be an `integer` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3637
* Add more exceptions [E1040](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1040) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3636

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.11.0...v1.11.1

### v1.11.0
## What's Changed
* Create rule [E3055](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3055) to validate CreationPolicy by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3609
* Update CloudFormation schemas to 2024-08-21 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3602
* Generate schema artifacts on release by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3611
* Fix integration tests by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3615
* Add assumed role to policy AWS by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3621
* Fix pretty print with pipes by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3622
* Require at least one element in LSI `if` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3623

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.10.3...v1.11.0

### v1.10.3
## What's Changed
* Look at `OriginGroups` too for rule [E3057](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3057) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3607
* Continue on template decode errors by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3605

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.10.2...v1.10.3

### v1.10.2
## What's Changed
* Fix an issue when scanning metadata by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3596
* Update getatt resolution for better regional support by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3597
* anyOf only returns Ws and Is when there are Es by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3600
* Update CloudFormation schemas to 2024-08-15 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3591

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.10.1...v1.10.2

### v1.10.1
## What's Changed
* Update rule [E3054](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3054) to not alert when `NetworkMode` is set to `awsvpc` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3593

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.10.0...v1.10.1

### v1.10.0
## What's Changed
* Add rule [E3052](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3052), [E3053](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3053), [E3054](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3054) to validate ECS configs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3546
* Add rule to [E3057](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3057) to validate TargetOriginId in a DefaultCacheBehavior by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3561
* Update CloudFormation schemas to 2024-08-12 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3581

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.9.7...v1.10.0

### v1.9.7
## What's Changed
* Add Value to path in [E6101](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6101) as we descend by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3582
* Smarter flow to rule [E6101](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6101) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3583

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.9.6...v1.9.7

### v1.9.6
## What's Changed
* Update schema patching and fix some issues by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3570
* Update regex pattern for rule I3042 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3572
* Better logic for empty yaml files by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3574
* Update pre-commit to 2024-08-08 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3575
* Update CloudFormation schemas to 2024-08-08 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3569

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.9.5...v1.9.6

### v1.9.5
## What's Changed
* Increase the max value of `AWS::Cognito::UserPoolClient#RefreshTokenValidity` to `315360000` by @BR0kEN- in https://github.com/aws-cloudformation/cfn-lint/pull/3567
* Update CloudFormation schemas to 2024-08-05 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3539

## New Contributors
* @BR0kEN- made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/3567

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.9.4...v1.9.5

### v1.9.4
## What's Changed
* Add logic to handle Ref `AWS::NoValue` in list by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3563

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.9.3...v1.9.4

### v1.9.3
## What's Changed
* Update schema filtering to use new condition logic by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3552
* Update [E3615](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3615) to validate all CloudWatch Alarm periods by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3556
* Better type checking for `null` types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3557
* Add `dependentExcluded` for `AbortIncompleteMultipartUpload` in `AWS::S3::Bucket` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3558

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.9.2...v1.9.3

### v1.9.2
## What's Changed
* Update [W3663](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3663) to skip validation when Sub by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3548
* Update [E3673](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3673) to return the rule in `ValidationError` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3548

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.9.1...v1.9.2

### v1.9.1
## What's Changed
* Update rule [E3049](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3049) to only trigger when host port is 0 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3543

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.9.0...v1.9.1

### v1.9.0
## What's Changed
* Better iam policies by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3530
* Create rule [W3663](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3663) to validate lmbd permission account by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3523
* Context condition logic by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3532
* Create rule [E3673](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3673) to validate ImageId being required on an instance by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3513
* Create rule [E3049](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3049) to validate ECS Task/Service and LB target configuration with dynamic host ports by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3513
* Allow more types in Metadata by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3536
* Update CloudFormation schemas to 2024-07-29 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3533

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.8.2...v1.9.0

### v1.8.2
## What's Changed
* `AutoMinorVersionUpgrade` can be used with Aurora clusters by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3522
* A bunch of fixes for state machines by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3528

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.8.1...v1.8.2

### v1.8.1
## What's Changed
* Don't scan `DefinitionString` in rule [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3519

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.8.0...v1.8.1

### v1.8.0
## What's Changed
* Add rule [E3663](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3663) to validate lambda fn env vars by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3505
* Allow for vCPU and GB in ECS task rules [E3047](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3047) and [E3048](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3048) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3515
* Update CloudFormation schemas to 2024-07-17 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3504

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.7.2...v1.8.0

### v1.7.2
## What's Changed
* Add 1.0 to SSM document versions by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3511

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.7.1...v1.7.2

### v1.7.1
## What's Changed
* Fix sub regex resolver to always return a string by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3508

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.7.0...v1.7.1

### v1.7.0
## What's Changed
* Don't validate [W2001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2001) when using Transform by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3501
* Fix an issue with endless loops in Fn::Sub by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3503
* Move rule to [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to [E3601](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3601) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3502
* Add start to SSM json schemas by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3471
* Add two new rules to validate fargate tasks by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3464
* Update CloudFormation schemas to 2024-07-15 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3494
* Convert resolver errors to warnings by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3493

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.6.1...v1.7.0

### v1.6.1
## What's Changed
* SAM transform replace AutoPublishCodeSha256 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3497
* Change return type of conditions `build_scenerios_on_region` to be a `list[bool]` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3498

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.6.0...v1.6.1

### v1.6.0
## What's Changed
* Update CloudFormation schemas to 2024-07-11 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3484
* Return all errors from resolution by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3489
* Disable [W1020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1020) when using SAM by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3491
* Use region when looking for a resolver being satisfied by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3490

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.5.3...v1.6.0

### v1.5.3
## What's Changed
* Load registry schemas before implementing patching by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3486
* Force resolve validation to not use strict types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3488

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.5.2...v1.5.3

### v1.5.2
## What's Changed
* Update CloudFormation schemas to 2024-07-09 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3457
* Update logging configuration to not log when used as a library by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3479
* Add `AWS::ServiceCatalog::CloudFormationProvisionedProduct` to exceptions for [E1040](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1040) by @kylekluever in https://github.com/aws-cloudformation/cfn-lint/pull/3481
* Allow ICMP to have `FromPort` other than -1 with `ToPort` -1 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3482

## New Contributors
* @kylekluever made their first contribution in https://github.com/aws-cloudformation/cfn-lint/pull/3481

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.5.1...v1.5.2

### v1.5.1
## What's Changed
* Switch type comparison in BaseFn to use is_types_compatible by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3461
* Update [E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015) to split defaults on comma by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3466
* Don't fail `anyOf` on warnings by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3469
* Allow `Transform` section to have the full transform def by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3470
* Update `GetAtt` logic for `AWS::ServiceCatalog::CloudFormationProvisionedProduct` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3475
* Remove `requiredXor` for `AWS::EC2::Instance` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/#3477

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.5.0...v1.5.1

### v1.5.0
## What's Changed
* Update mappings to support transforms at the root level by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3439
* Update `CfnLintJsonSchema` based rules for dynamic references by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3442
* Fix tagging examples by @michael-k in https://github.com/aws-cloudformation/cfn-lint/pull/3448
* Add `full` keyword to optional dependencies by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3454
* Load registry schemas if type match by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3450
* Update helpers.py with DocDB snapshot type by @marty-sullivan in https://github.com/aws-cloudformation/cfn-lint/pull/3455
* Update CloudFormation schemas to 2024-07-02 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3447

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.4.2...v1.5.0

### v1.4.2
## What's Changed
* Fix JSON based tags for many types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3437

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.4.1...v1.4.2

### v1.4.1
## What's Changed
* Fix JSON based tags for many of the Glue types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3434

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.4.0...v1.4.1

### v1.4.0
## What's Changed
* Default `EngineMode` for [E3686](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3686) is `provisioned` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3425
* Update docdb engine version to have `5.0.0` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3428
* In legacy RulesCollection validate the rule is enabled before returning result by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3429
* Convert all json properties to support `string` and `object` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3423
* Patch in better validation for `Tags` properties that just have `type` `object` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3423

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.3.7...v1.4.0

### v1.3.7
## What's Changed
* Consider output conditions in [E6101](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6101) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3414
* Bring back `Transform` after SAM removes them by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3417
* Handle `Fn::Transform`s inside Mappings by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3419
* Add logic to update [E3682](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3682) to require `Engine` by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3419

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.3.6...v1.3.7

### v1.3.6
## What's Changed
* Remove falsy issues with FindInMap resolution by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3410
* Remove resolution errors when default value Ref AWS::NoValue and bad mappings in FindInMap by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3410
* Patch AWS::ImageBuilder::ContainerRecipe.InstanceConfiguration by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3413

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.3.5...v1.3.6

### v1.3.5
## What's Changed
* Allow Ref AWS::NoValue in FindInMap parameters by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3399
* Update policy principal validation logic by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3400
* Add Fn::Cidr as Fn::Join supported function by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3401
* Update CloudFormation schemas to 2024-06-25 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3313
* Return resolution errors by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3402
* Don't issue dynamicref issues in other fns by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3404
* Greatly simplify `FindInMap` resolution by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3406

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.3.4...v1.3.5

### v1.3.4
## What's Changed
* Clean up errors in the schemas by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3375
* Relax [E3041](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3041) to support DNS root records by @jakob-keller in https://github.com/aws-cloudformation/cfn-lint/pull/3377
* Allow `AllowedPattern` with AWS type parameters by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3388
* Default fn validator context will be not strict type checking by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3386
* Update IAM resource ARN patterns by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3389
* Update resolution validation to only return an error if there are no valid values by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3390
* Better resolution of mappings in transform by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3392


**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.3.3...v1.3.4

### v1.3.3
## What's Changed
* Remove rule setting in `PropertyNames` rule by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3365
* update logic in rule [E3686](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3686) by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3367
* Patch `AWS::Glue::SecurityConfiguration` and other resource issues by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3371
* Parameter of `List<Number>` can have an integer default by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3372
* Better comparison of json schema types for cfn usage by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3373

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.3.2...v1.3.3

### v1.3.2
## What's Changed
* Switch max condition logic to attemptes over returned by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3359
* Update maintenance job to get data from boto by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3361
* Update md5 creation to work better on FIPS compliant OSes by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3362
* Add in awslogs-create-group to ECS task logging by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3363

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.3.1...v1.3.2

### v1.3.1
## What's Changed
* Update some docs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3314
* Update policy can have non strict types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3315
* Add AWS::SSM::Parameter::Value<String> to use AllowedPattern by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3332
* Allow `Fn::GetAtt` to be an array in Join by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3333
* Skip empty strings in action validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3337
* Don't validate dynamic references inside fn by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3335
* Only escape type checking for pkg params when strict types is false by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3338
* Remove additionalItems in prefix validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3339
* Remove pattern from tag key/value validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3341
* Add logic to ImageId format for SSM by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3340
* Remove Refs to yourself in Fn::Sub by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3342
* Update resource pattern for policy validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3343
* Update logic on GetAtts for resources that have all attrs by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3344
* Allow capital letters for rule W3687 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3345
* Skip getatt validation with custom resources by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3346
* Remove AWS::EC2::LaunchTemplate requiredXor value for data by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3347
* Update Null conditions to be scalar or singular by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3349
* Condition satisfaction checks to raise error when unknown by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3350
* Remove \/ as valid escape in yaml by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3331
* Update CodeBuild::Project FilterGroup types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3351
* Update SQS MessageRetentionPeriod minimum by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3355
* Backwards compatiblity for cloudformation-cli module validation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3354
* Allow OAI IDs in IAM policies by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3357

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.3.0...v1.3.1

### v1.3.0
## What's Changed
* Allow IAM principal to be str or a list by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3306
* Update CloudFormation schemas to 2024-06-18 by @github-actions in https://github.com/aws-cloudformation/cfn-lint/pull/3309
* Array of strings are allowed as output value types by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3312


**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a11...v1.3.0

### v1.2.5a11
## What's Changed
* Update CloudFormation schemas to 2024-06-17 by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3299
* Cleanup rule pytest logic to make life easier by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3285
* Cleanup `cfn_path` generation by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3287
* Add error catching to better handle rule issues by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3289
* Fix an issue with SSM params for ForEach by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3294
* V1 - more typing and cleanup by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3296
* Update resolver logic to see if parameter will result in applied conditions still being valid by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3303
* Update rule [W2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2531) to validate when the specified runtime is deprecated by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3304
* Update rule [E2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2531) to validate when you can no longer create a lambda function with the specified runtime by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3304
* Create rule [E2533](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2533) to validate when you can no longer update a lambda function with the specified runtime by @kddejong in https://github.com/aws-cloudformation/cfn-lint/pull/3304

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a10...v1.2.5.a11

### v1.2.5a10
## What's Changed
* Update CloudFormation schemas to `2024-06-07` by @kddejong in (pull #[3249](https://github.com/aws-cloudformation/cfn-lint/pull/3249))
* Add rule [E3040](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3040) to validate a developer isn't using a read only property by @kddejong in (pull #[3275](https://github.com/aws-cloudformation/cfn-lint/pull/3275))
* Add AWS custom `format` types `AWS::EC2::SecurityGroup.GroupId`, `AWS::EC2::SecurityGroup.GroupName` by @kddejong in (pull #[3274](https://github.com/aws-cloudformation/cfn-lint/pull/3274))
* Add AWS custom `format` types `AWS::EC2::VPC.Id`, `AWS::EC2::Image.Id` by @kddejong in (pull #[3271](https://github.com/aws-cloudformation/cfn-lint/pull/3271))
* Break resolver functionality into its own package by @kddejong in (pull #[3271](https://github.com/aws-cloudformation/cfn-lint/pull/3271))
* Remove `awsType` and convert them to `cfnLint` keyword by @kddejong in (pull #[3262](https://github.com/aws-cloudformation/cfn-lint/pull/3262))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a9...v1.2.5.a10


### v1.2.5a9
## What's Changed
* Update CloudFormation schemas to 2024-05-14 by @kddejong in (pull #[3234](https://github.com/aws-cloudformation/cfn-lint/pull/3234))
* Upgrade more rules to v1 by @kddejong (pull #[3243](https://github.com/aws-cloudformation/cfn-lint/pull/3243)), (pull #[3237](https://github.com/aws-cloudformation/cfn-lint/pull/3237)), (pull #[3222](https://github.com/aws-cloudformation/cfn-lint/pull/3222))
* Enumerate FindInMap when can't be resolved (pull #[3247](https://github.com/aws-cloudformation/cfn-lint/pull/3247))
* Cleanup Rules from ` __init__` by @kddejong (pull #[3235](https://github.com/aws-cloudformation/cfn-lint/pull/3235))
* Add ability for child rule to claim who their parent is by @kddejong (pull #[3231](https://github.com/aws-cloudformation/cfn-lint/pull/3231))
* Make `cfnLint` keyword dynamic by @kddejong (pull #[3225](https://github.com/aws-cloudformation/cfn-lint/pull/3225))
* Remove rule [E2504](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2504) and add back in [E3671](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3671) by @kddejong (pull #[3220](https://github.com/aws-cloudformation/cfn-lint/pull/3220))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a8...v1.2.5.a9


### v1.2.5a8
## What's Changed
* Update CloudFormation schemas to 2024-05-03 by @kddejong in (pull #[3192](https://github.com/aws-cloudformation/cfn-lint/pull/3192))
* Fix issue in [I3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3013) with multiple resources (#) by @kddejong (pull #[3212](https://github.com/aws-cloudformation/cfn-lint/pull/3212))
* Allow `Fn::Transform` inside a `Fn::Sub` (pull #[3213](https://github.com/aws-cloudformation/cfn-lint/pull/3213))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a7...v1.2.5.a8

### v1.2.5a7
## What's Changed
* Update CloudFormation schemas to 2024-04-24 by @kddejong in (pull #[3159](https://github.com/aws-cloudformation/cfn-lint/pull/3159))
* Fix config of regions in TemplateRunner by @kddejong in (pull #[3164](https://github.com/aws-cloudformation/cfn-lint/pull/3164))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a6...v1.2.5.a7

### v1.2.5a6
## What's Changed
* Add a bunch of DynamoDB rules and schema changes by @kddejong in (pull #[3133](https://github.com/aws-cloudformation/cfn-lint/pull/3133))
* Don't support resources in a FindInMap by @kddejong (pull #[3120](https://github.com/aws-cloudformation/cfn-lint/pull/3120))
* Create rules W3689 and W3688 to do validation of AWS::RDS::DBCluster by @kddejong (pull #[3118](https://github.com/aws-cloudformation/cfn-lint/pull/3118))
* Create rules E3660 to do validation of Rest API configuration with OpenAPI by @kddejong (pull #[3117](https://github.com/aws-cloudformation/cfn-lint/pull/3117))
* Update specs to 2024/04/15 (pull #[3146](https://github.com/aws-cloudformation/cfn-lint/pull/3146))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a5...v1.2.5.a6

### v1.2.5a5
## What's Changed
* Show all errors in a validation schema by @kddejong in (pull #[3097](https://github.com/aws-cloudformation/cfn-lint/pull/3097))
* Remove `description` from schemas (pull #[3094](https://github.com/aws-cloudformation/cfn-lint/pull/3094))
* Update specs to 2024/03/14 (pull #[3094](https://github.com/aws-cloudformation/cfn-lint/pull/3094))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a4...v1.2.5.a5

### v1.2.5a4
## What's Changed
* New rules for RDS DBCluster E3692,E3694,E3694 by @kddejong in (pull #[3094](https://github.com/aws-cloudformation/cfn-lint/pull/3094))
* New rule E3689 to validate DBCluster monitoring config by @kddejong in (pull #[3089](https://github.com/aws-cloudformation/cfn-lint/pull/3089))
* New rule W4005 to validate cfn-lint config in metadata @kddejong in (pull #[3088](https://github.com/aws-cloudformation/cfn-lint/pull/3088))
* Update specs to 2024/03/11 (pull #[3094](https://github.com/aws-cloudformation/cfn-lint/pull/3094))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a3...v1.2.5.a4

### v1.2.5a3
## What's Changed
* Increased validation of dynamic references by @kddejong in (pull #[3064](https://github.com/aws-cloudformation/cfn-lint/pull/3064))
* Increased GetAtt and Sub typing support by @kddejong in (pull #[3075](https://github.com/aws-cloudformation/cfn-lint/pull/3075))
* Add requiredXor for CloudFront distribution cache behavior by @kddejong in (pull #[3078](https://github.com/aws-cloudformation/cfn-lint/pull/3078))
* Update specs to 2024/02/28 (pull #[3081](https://github.com/aws-cloudformation/cfn-lint/pull/3081))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a2...v1.2.5.a3

### v1.2.5a2
## What's Changed
* Set Application location when its a string by @kddejong in (pull #[3060](https://github.com/aws-cloudformation/cfn-lint/pull/3060))
* Add getatt support for registry schemas by @kddejong in (pull #[3061](https://github.com/aws-cloudformation/cfn-lint/pull/3061))
* Remove some extra unneeded code by @kddejong in (pull #[3062](https://github.com/aws-cloudformation/cfn-lint/pull/3062))
* Remove rule W1011 (pull #[3055](https://github.com/aws-cloudformation/cfn-lint/pull/3055))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.5.a1...v1.2.5.a2

### v1.2.5a1
###### Features
* Fix an issue when determining if it is supposed to be nested `json` @kddejong (pull #[3050](https://github.com/aws-cloudformation/cfn-lint/pull/3050))
* Fix an issue where Resource `Type` validation was happening twice @kddejong (pull #[3050](https://github.com/aws-cloudformation/cfn-lint/pull/3050))

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.4.a1...v1.2.5.a1

### v1.2.4a1
###### Features
* Switch from `awsType` to `cfnLint` @kddejong
* Update rule to [W3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3037) for json schema based validation @kddejong
* Update rule [E3025](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3025) to validate RDS instance class by license @kddejong
* Remove need for `sub_node`

**Full Changelog**: https://github.com/aws-cloudformation/cfn-lint/compare/v1.2.3.a1...v1.2.4.a1

### v1.2.3a1
###### Features
- Add rule [E3019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3019) to validate primaryIdentifiers are unique (pull #[3023](https://github.com/aws-cloudformation/cfn-lint/pull/3023))
- Add rule [E3687](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3687) to validate ToPort and FromPort (pull #[E3026](https://github.com/aws-cloudformation/cfn-lint/pull/E3026))
- Add rule [W3687](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3687) to validate ToPort and FromPort (pull #[E3026](https://github.com/aws-cloudformation/cfn-lint/pull/E3026))
- Add rule [E3688](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3688) to validate both ToPort,FromPort are -1 (pull #[E3026](https://github.com/aws-cloudformation/cfn-lint/pull/E3026))
- Add rule [E3021](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3021) for validate tagging values (pull #[3031](https://github.com/aws-cloudformation/cfn-lint/pull/3031))
###### CloudFormation Specifications
- Update `ResourcePath` `pattern` to check for starting `/` (pull #[3019](https://github.com/aws-cloudformation/cfn-lint/pull/3019))
###### Fixes
- Handle refs in REF type checks (pull #[3024](https://github.com/aws-cloudformation/cfn-lint/pull/3024))
- Ignore_checks was being ignored when the rule was a parent (pull #[3032](https://github.com/aws-cloudformation/cfn-lint/pull/3032))
- Additional GetAtt support for non registry resources (pull #[3027](https://github.com/aws-cloudformation/cfn-lint/pull/3027))

### v1.2.2a1
###### Features
- Add rule [E3046](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2530) to validate ECS log config when AWS (pull #[2990](https://github.com/aws-cloudformation/cfn-lint/pull/2990))
- Add `dependentExcluded` keyword to json schema validation (pull #[3002](https://github.com/aws-cloudformation/cfn-lint/pull/3002))
- Add `requiredXor` keyword to json schema validation (pull #[2997](https://github.com/aws-cloudformation/cfn-lint/pull/2997))
- Add `requiredOr` keyword to json schema validation (pull #[2997](https://github.com/aws-cloudformation/cfn-lint/pull/2997))
- Add `uniqueKeys` keyword to json schema validation (pull #[2992](https://github.com/aws-cloudformation/cfn-lint/pull/2992))
###### Fixes
- Make context more effecient (pull #[3007](https://github.com/aws-cloudformation/cfn-lint/pull/3007))

### v1.2.1a3
###### Fixes
- Pass through all errors from `Fn::If`` (pull #[2583](https://github.com/aws-cloudformation/cfn-lint/pull/2583))

### v1.2.1a2
###### Fixes
- Redo AWS::CloudFormation::Init validation (pull #[2583](https://github.com/aws-cloudformation/cfn-lint/pull/2583))
- Redo runner logic and keep backwards compatibility of the API (pull #[2583](https://github.com/aws-cloudformation/cfn-lint/pull/2583))

### v1.2.1a1
###### Fixes
- Fix `FnGetAtt` to better validate GetAtt types against JSON Schemas (pull #[2583](https://github.com/aws-cloudformation/cfn-lint/pull/2583))

### v1.2.0a1
###### Features
- Convert Outputs, Parameters, and Mappings validationg to JSON Schema rules (pull #[2583](https://github.com/aws-cloudformation/cfn-lint/pull/2583))
###### CloudFormation Specifications
- Update CloudFormation schemas from 2023/11/13 (pull #[2583](https://github.com/aws-cloudformation/cfn-lint/pull/2583))

### v1.1.0a2
###### CloudFormation Specifications
- Update CloudFormation schemas from 2023/06/21 (pull #[2774](https://github.com/aws-cloudformation/cfn-lint/pull/2774))
###### Fixes
- Move required field for lambda eventsource mappings (pull #[2775](https://github.com/aws-cloudformation/cfn-lint/pull/2775))

### v1.1.0a1
###### Fixes
- Internalize json schema work and customize for CloudFormation purposes (pull #[2730](https://github.com/aws-cloudformation/cfn-lint/issues/2730))
- Fix an issue where disabled rules will result in an error (pull #[2739](https://github.com/aws-cloudformation/cfn-lint/issues/2739))
- Fix an issue where GetAtts of arrays are dropped (pull #[2740](https://github.com/aws-cloudformation/cfn-lint/issues/2740))
- Switch to pyproject.toml and pre-commit for lint (pull #[2749](https://github.com/aws-cloudformation/cfn-lint/issues/2749))
- Move `cfnSchema` into patching as needed (pull #[2752](https://github.com/aws-cloudformation/cfn-lint/issues/2752))
- Rework how we handle CloudFormation functions (pull #[2760](https://github.com/aws-cloudformation/cfn-lint/issues/2760))

### v1.0.0.rc2
###### Fixes
- Rewrite JSON schema validators to better handle CloudFormation functions (pull #[2730](https://github.com/aws-cloudformation/cfn-lint/issues/2730))
- Fix an issue when the resource type isn't available for an output (pull #[2730](https://github.com/aws-cloudformation/cfn-lint/issues/2730))
- Update JSON schema for resource configuration to handle Language Extensions for `DeletionPolicy` (pull #[2730](https://github.com/aws-cloudformation/cfn-lint/issues/2730))
- Update condition logic to include resource level conditions (pull #[2737](https://github.com/aws-cloudformation/cfn-lint/issues/2737))

### v1.0.0.rc1
###### Fixes
- Test schemas and patch as needed (pull #[2725](https://github.com/aws-cloudformation/cfn-lint/issues/2725))

### v1.0.0.a3
###### Features
- Large rewrite and simplification to JSON Schema validation (pull #[2606](https://github.com/aws-cloudformation/cfn-lint/issues/2606))
- Allow for integration the configuration of additional registry schemas (pull #[2710](https://github.com/aws-cloudformation/cfn-lint/issues/2710))
- Validate schema configuration (pull #[2708](https://github.com/aws-cloudformation/cfn-lint/issues/2708))
- Add in `enum` values from botocore (pull #[2705](https://github.com/aws-cloudformation/cfn-lint/issues/2705) and #[2702](https://github.com/aws-cloudformation/cfn-lint/issues/2702))
- Add many JSON schemas to provide additional validation (pull #[2693](https://github.com/aws-cloudformation/cfn-lint/issues/2693) and #[2687](https://github.com/aws-cloudformation/cfn-lint/issues/2687))
- Add json schema for CW Alarm period when in the AWS namespace (pull #[2685](https://github.com/aws-cloudformation/cfn-lint/issues/2685))
- Include launch template security group schema (pull #[2681](https://github.com/aws-cloudformation/cfn-lint/issues/2681))
- Update rule E3033 to include minLength (pull #[2680](https://github.com/aws-cloudformation/cfn-lint/issues/2680))

### v1.0.0.a2
###### Features
- Fix packaging missing new json files (pull #[2606](https://github.com/aws-cloudformation/cfn-lint/issues/2606))

### v1.0.0.a1
###### Features
- Large re-write to migrate from CloudFormation specs to CloudFormation resource provider schemas (pull #[2606](https://github.com/aws-cloudformation/cfn-lint/issues/2606))

### v0.87.1
###### CloudFormation Specifications
- Update CloudFormation specs to `172.0.0` (pull #[3181](https://github.com/aws-cloudformation/cfn-lint/pull/3181))
###### Fixes
- Continue to walk the FindInMap components in transform (pull #[3203](https://github.com/aws-cloudformation/cfn-lint/pull/3203))
- Fix an issue with refs in registry schemas (pull #[3189](https://github.com/aws-cloudformation/cfn-lint/pull/3189))
- Add `AWS::Kinesis::Stream` to be a stateful resource (pull #[3188](https://github.com/aws-cloudformation/cfn-lint/pull/3188))

### v0.87.0
###### CloudFormation Specifications
- Update CloudFormation specs to `171.0.0` (pull #[3160](https://github.com/aws-cloudformation/cfn-lint/pull/3160))
###### Fixes
- When using a list param in foreach pass back select statements when no allowed value (pull #[3176](https://github.com/aws-cloudformation/cfn-lint/pull/3176))
- Fix an issue with graphs and pydot and not quoting attrs (pull #[3177](https://github.com/aws-cloudformation/cfn-lint/pull/3177))
- Update [I3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3013) as read replicas don't need backup period (pull #[3171](https://github.com/aws-cloudformation/cfn-lint/pull/3171))
- Change filenames to be OS specific paths (pull #[3170](https://github.com/aws-cloudformation/cfn-lint/pull/3170))
- Update [E8001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8001) to validate null Condition section (pull #[3169](https://github.com/aws-cloudformation/cfn-lint/pull/3169))

### v0.86.4
###### CloudFormation Specifications
- Update CloudFormation specs to `170.0.0` (pull #[3149](https://github.com/aws-cloudformation/cfn-lint/pull/3149))
###### Fixes
- Only pick up `.json` files when using registry schemas (pull #[3150](https://github.com/aws-cloudformation/cfn-lint/pull/3150))
- Update IAM policy validation to not allow `Action` and `NotAction` (pull #[3145](https://github.com/aws-cloudformation/cfn-lint/pull/3145))
- Update IAM policy validation to not allow `Principal` and `NotPrincipal` (pull #[3145](https://github.com/aws-cloudformation/cfn-lint/pull/3145))
- Update IAM policy validation to not allow `Resource` and `NotResource` (pull #[3145](https://github.com/aws-cloudformation/cfn-lint/pull/3145))

### v0.86.3
###### CloudFormation Specifications
- Update CloudFormation specs to `169.0.0` (pull #[3135](https://github.com/aws-cloudformation/cfn-lint/pull/3135))
- Support `db2-ae` and `db2-se` RDS engines for `AWS::RDS::DBInstance.Engine` (pull #[3139](https://github.com/aws-cloudformation/cfn-lint/pull/3139))
###### Fixes
- Safely get `readOnlyProperties` (pull #[3141](https://github.com/aws-cloudformation/cfn-lint/pull/3141))

### v0.86.2
###### CloudFormation Specifications
- Update CloudFormation specs to `168.0.0` (pull #[3127](https://github.com/aws-cloudformation/cfn-lint/pull/3127))
- Remove `AWS::RDS::DBCluster` from exclusive checks (pull #[3119](https://github.com/aws-cloudformation/cfn-lint/pull/3119))
###### Fixes
- When doing a transform pass back FindInMap when resolution failure (pull #[3131](https://github.com/aws-cloudformation/cfn-lint/pull/3131))
- Update deprecated Lambda runtimes (pull #[3113](https://github.com/aws-cloudformation/cfn-lint/pull/3113))

### v0.86.1
###### CloudFormation Specifications
- Update CloudFormation specs to `165.0.0` (pull #[3092](https://github.com/aws-cloudformation/cfn-lint/pull/3092))
###### Fixes
- RDS DB Cluster remove MasterUserPassword from exclusion with MasterUsername (pull #[3106](https://github.com/aws-cloudformation/cfn-lint/pull/3106))
- fix an issue when searching for Ref in tojsonstring (pull #[3107](https://github.com/aws-cloudformation/cfn-lint/pull/3107))

### v0.86.0
###### Feature
- Disable and configure certain rules when template is from CDK (pull #[2971](https://github.com/aws-cloudformation/cfn-lint/pull/2971))
###### CloudFormation Specifications
- Update CloudFormation specs to `163.0.0` (pull #[3076](https://github.com/aws-cloudformation/cfn-lint/pull/3076))

### v0.85.3
###### CloudFormation Specifications
- Update CloudFormation specs to `162.0.0` (pull #[3069](https://github.com/aws-cloudformation/cfn-lint/pull/3069))
###### Fixes
- Raise error if any key in a mapping is null (pull #[3073](https://github.com/aws-cloudformation/cfn-lint/pull/3073))
- Add getatt support for registry schemas (pull #[3061](https://github.com/aws-cloudformation/cfn-lint/pull/3061))
- Set Application location when its a string in SAM transform (pull #[3060](https://github.com/aws-cloudformation/cfn-lint/pull/3060))

### v0.85.2
###### CloudFormation Specifications
- Update CloudFormation specs to `160.0.0` (pull #[3054](https://github.com/aws-cloudformation/cfn-lint/pull/3054))

### v0.85.1
###### CloudFormation Specifications
- Update CloudFormation specs to `158.0.0` (pull #[3039](https://github.com/aws-cloudformation/cfn-lint/pull/3039))
###### Fixes
- Fix an issue with using SAM and a GetAtt (pull #[3042](https://github.com/aws-cloudformation/cfn-lint/pull/3042))

### v0.85.0
###### Feature
- Update rule [E3027](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3027) to validate rate periods (pull #[3017](https://github.com/aws-cloudformation/cfn-lint/pull/3017))
- Add support new language extension foreach capabilities `&{parameter}` (pull #[3033](https://github.com/aws-cloudformation/cfn-lint/pull/3033))
- Passthrough metadata into SAM translator (pull #[3030](https://github.com/aws-cloudformation/cfn-lint/pull/3030))
- Switch to using path and resource names for directives (pull #[3035](https://github.com/aws-cloudformation/cfn-lint/pull/3035))
###### CloudFormation Specifications
- Update CloudFormation specs to `156.0.0` (pull #[3029](https://github.com/aws-cloudformation/cfn-lint/pull/3029))

### v0.84.0
###### CloudFormation Specifications
- Update CloudFormation specs to `154.0.0` (pull #[3005](https://github.com/aws-cloudformation/cfn-lint/pull/3005))
- Add db.serverless to neptune instance classes (pull #[3009](https://github.com/aws-cloudformation/cfn-lint/pull/3009))
###### Fixes
- Drop python 3.7 support (pull #[3005](https://github.com/aws-cloudformation/cfn-lint/pull/3005))

### v0.83.8
###### CloudFormation Specifications
- Update CloudFormation specs to `153.0.0` (pull #[2986](https://github.com/aws-cloudformation/cfn-lint/pull/2986))
###### Fixes
- Remove rule [E2506](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2506) which results in false positive (pull #[3001](https://github.com/aws-cloudformation/cfn-lint/pull/3001))
- Return dict str_node when doing transform (pull #[2996](https://github.com/aws-cloudformation/cfn-lint/pull/2996))

### v0.83.7
###### CloudFormation Specifications
- Update CloudFormation specs to `152.0.0` (pull #[2984](https://github.com/aws-cloudformation/cfn-lint/pull/2984))
- Add `ca-west-1` region (pull #[2980](https://github.com/aws-cloudformation/cfn-lint/pull/2980))

### v0.83.6
###### CloudFormation Specifications
- Update CloudFormation specs to `151.0.0` (pull #[2969](https://github.com/aws-cloudformation/cfn-lint/pull/2969))
###### Fixes
- Fix LanguageTransformer to better handle `Fn::GetAtt` dot notation in `Fn::Sub` (pull #[2974](https://github.com/aws-cloudformation/cfn-lint/pull/2974))
- Update rule [E2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2530) and [I2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I2530) to support regionality of the `SnapStart` feature (pull #[2973](https://github.com/aws-cloudformation/cfn-lint/pull/2973))

### v0.83.5
###### CloudFormation Specifications
- Update CloudFormation specs to `150.0.0` (pull #[2963](https://github.com/aws-cloudformation/cfn-lint/pull/2963))
- Patch in `TargetObjectKeyFormat` for `AWS::S3::Bucket` (pull #[2966](https://github.com/aws-cloudformation/cfn-lint/pull/2966))
###### Fixes
- Update rule [E3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3013) to ignore dynamic references in CloudFront aliases (pull #[2967](https://github.com/aws-cloudformation/cfn-lint/pull/2967))

### v0.83.4
###### CloudFormation Specifications
- Update CloudFormation specs to `149.0.0` (pull #[2951](https://github.com/aws-cloudformation/cfn-lint/pull/2951))
- Add `KeyID` as a target for `TargetKeyId` (pull #[2953](https://github.com/aws-cloudformation/cfn-lint/pull/2953))

### v0.83.3
###### CloudFormation Specifications
- Update CloudFormation specs to include `python3.12` (pull #[2947](https://github.com/aws-cloudformation/cfn-lint/pull/2947))

### v0.83.2
###### CloudFormation Specifications
- Update CloudFormation specs to `148.0.0` (pull #[2942](https://github.com/aws-cloudformation/cfn-lint/pull/2942))
- Add in `LoadBalancerArn` to `LoadBalancerV2Arn` (pull #[2936](https://github.com/aws-cloudformation/cfn-lint/pull/2936))

### v0.83.1
###### CloudFormation Specifications
- Update CloudFormation specs to `146.0.0` (pull #[2921](https://github.com/aws-cloudformation/cfn-lint/pull/2921))
###### Fixes
- Update [E3036](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3036) and [E3035](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3035) to allow more FNs (pull #[2928](https://github.com/aws-cloudformation/cfn-lint/pull/2928))
- Update [I3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3037) to have exceptions `Command` (pull #[2927](https://github.com/aws-cloudformation/cfn-lint/pull/2927))

### v0.83.0
###### Features
- Add rule [E3045](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3045) to validate `AccessControl`s are specified when using `AccessControl` (pull #[2906](https://github.com/aws-cloudformation/cfn-lint/pull/2906))
- Add rule [W3045](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3045) to alert on usage of legacy capability `AccessControl` (pull #[2906](https://github.com/aws-cloudformation/cfn-lint/pull/2906))
###### CloudFormation Specifications
- Update CloudFormation specs to `145.0.0` (pull #[2909](https://github.com/aws-cloudformation/cfn-lint/pull/2909))

### v0.82.2
###### Fixes
- Update [I2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I2530) validates its using Java runtimes greater than 8 (pull #[2916](https://github.com/aws-cloudformation/cfn-lint/pull/2916))

### v0.82.1
###### Fixes
- Update [E2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2530) and [I2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I2530) to make sure `Runtime` is a string before using `startswith` (pull #[2912](https://github.com/aws-cloudformation/cfn-lint/pull/2912))

### v0.82.0
###### Features
- Add rule [W2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2530) to warn when `SnapStart` isn't configured correctly (pull #[2905](https://github.com/aws-cloudformation/cfn-lint/pull/2905))
- Add rule [I2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2530) to warn when `SnapStart` isn't configured on newer Java runtimes (pull #[2905](https://github.com/aws-cloudformation/cfn-lint/pull/2905))
- Add rule [E2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2530) to error when `SnapStart` is configured on an unsupported runtime (pull #[2905](https://github.com/aws-cloudformation/cfn-lint/pull/2905))
###### CloudFormation Specifications
- Update CloudFormation specs to `144.0.0` (pull #[2898](https://github.com/aws-cloudformation/cfn-lint/pull/2898))

### v0.81.0
###### CloudFormation Specifications
- Update CloudFormation specs to `143.0.0` (pull #[2893](https://github.com/aws-cloudformation/cfn-lint/pull/2893))
###### Fixes
- Update language transformation to pass through empty objects (pull #[2899](https://github.com/aws-cloudformation/cfn-lint/pull/2899))
- Update rule [E1017](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1017) to allow `Fn::Select` to allow `Fn::Select` (pull #[2900](https://github.com/aws-cloudformation/cfn-lint/pull/2900))
- Update rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to support `ToleratedFailurePercentage` and `ItemBatcher` to `Map` (pull #[2901](https://github.com/aws-cloudformation/cfn-lint/pull/2901))

### v0.80.4
###### CloudFormation Specifications
- Update CloudFormation specs to `142.0.0` (pull #[2889](https://github.com/aws-cloudformation/cfn-lint/pull/2889))
###### Fixes
- Update rule [E2520](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2520) to allow for empty lists (pull #[2891](https://github.com/aws-cloudformation/cfn-lint/pull/2891))

### v0.80.3
###### CloudFormation Specifications
- Update CloudFormation specs to `141.0.0` (pull #[2879](https://github.com/aws-cloudformation/cfn-lint/pull/2879))
###### Fixes
- Update rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to include `CausePath` and `ErrorPath` key types to `Fail` state (pull #[2884](https://github.com/aws-cloudformation/cfn-lint/pull/2884))
- Update rule [E2520](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2520) to better match exclusive properties (pull #[2886](https://github.com/aws-cloudformation/cfn-lint/pull/2886))

### v0.80.2
###### Fixes
- Revert change #[2878](https://github.com/aws-cloudformation/cfn-lint/pull/2878) (pull #[2882](https://github.com/aws-cloudformation/cfn-lint/pull/2882))

### v0.80.1
###### CloudFormation Specifications
- Update CloudFormation specs to `140.0.0` (pull #[2870](https://github.com/aws-cloudformation/cfn-lint/pull/2870))
- Add `OriginAccessControlId` to `OnlyOne` (pull #[2878](https://github.com/aws-cloudformation/cfn-lint/pull/2878))
###### Fixes
- Allow `jsonschema` to be from v3.0.0 to v5 (pull #[2838](https://github.com/aws-cloudformation/cfn-lint/pull/2838))

### v0.79.11
###### Fixes
- Update [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) so all regex checks are run (pull #[2873](https://github.com/aws-cloudformation/cfn-lint/pull/2873))
- Update [E2520](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2520) to better skip properties we don't care about (pull #[2875](https://github.com/aws-cloudformation/cfn-lint/pull/2875))

### v0.79.10
###### CloudFormation Specifications
- Update CloudFormation specs to `139.0.0` (pull #[2865](https://github.com/aws-cloudformation/cfn-lint/pull/2865))
###### Fixes
- Force regex to be at least 2022 for typing parameter (pull #[2867](https://github.com/aws-cloudformation/cfn-lint/pull/2867))

### v0.79.9
###### CloudFormation Specifications
- Update CloudFormation specs to `138.0.0` (pull #[2857](https://github.com/aws-cloudformation/cfn-lint/pull/2857))
###### Fixes
- Fix `AWS::LanguageExtensions` to have regex escape for string replacement (pull #[2862](https://github.com/aws-cloudformation/cfn-lint/pull/2862))

### v0.79.8
###### CloudFormation Specifications
- Update CloudFormation specs to `136.0.0` (pull #[2848](https://github.com/aws-cloudformation/cfn-lint/pull/2848))
###### Fixes
- Added `ItemReader` key to StateMachine `Map` state (pull #[2850](https://github.com/aws-cloudformation/cfn-lint/pull/2850))
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to allow network load balancers to use security groups (pull #[2850](https://github.com/aws-cloudformation/cfn-lint/pull/2850))

### v0.79.7
###### CloudFormation Specifications
- Add region `il-central-1` (pull #[2836](https://github.com/aws-cloudformation/cfn-lint/pull/2836))
- Update CloudFormation specs to `135.0.0` (pull #[2837](https://github.com/aws-cloudformation/cfn-lint/pull/2837))
###### Fixes
- Allow for `RetainExceptOnCreate` for `DeletionPolicy` (pull #[2834](https://github.com/aws-cloudformation/cfn-lint/pull/2834))
- Fix language extension transform to resolve foreach refs in Sub parameters (pull #[2846](https://github.com/aws-cloudformation/cfn-lint/pull/2846))
- Fix language extension transform to allow `Fn::FindInMap` to return arrays (pull #[2845](https://github.com/aws-cloudformation/cfn-lint/pull/2845))

### v0.79.6
###### CloudFormation Specifications
- Fix `AWS::Glue::Job.Name` to use string min/max instead of number min/max (pull #[2831](https://github.com/aws-cloudformation/cfn-lint/pull/2831))

### v0.79.5
###### CloudFormation Specifications
- Update schema to spec conversions to include include a default string minimum value of 0 if not specified (pull #[2824](https://github.com/aws-cloudformation/cfn-lint/pull/2824))
- Update CloudFormation specs to `132.0.0` (pull #[2824](https://github.com/aws-cloudformation/cfn-lint/pull/2824))
###### Fixes
- Fix `AWS::LanguageExtensions` to not empty out a hardcoded string `Fn::FindInmap` that cannot be resolved (pull #[2827](https://github.com/aws-cloudformation/cfn-lint/pull/2827))

### v0.79.4
###### Fixes
- Fix `AWS::LanguageExtensions` to not fully resolve `Fn::FindInMap` unless in `Fn::ForEach` collection (pull #[2822](https://github.com/aws-cloudformation/cfn-lint/pull/2822))
- Update `convert_dict` to include `Mark` instead of tuple for default value (pull #[2821](https://github.com/aws-cloudformation/cfn-lint/pull/2821))

### v0.79.3
###### Fixes
- Fix `Conditions` logic to not crash on a condition that isn't found (pull #[2814](https://github.com/aws-cloudformation/cfn-lint/pull/2814))
- Update rule [E1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1011) to better handle `Fn::FindInMap` with `AWS::LanguageExtensions` (pull #[2814](https://github.com/aws-cloudformation/cfn-lint/pull/2814))
- Update rule [W2001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2001) to better handle `Ref` with `AWS::LanguageExtensions` (pull #[2814](https://github.com/aws-cloudformation/cfn-lint/pull/2814))

### v0.79.2
###### Features
- Add rule [E1032](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1032) to validate ForEach with transform (pull #[2809](https://github.com/aws-cloudformation/cfn-lint/pull/2809))
###### Fixes
- Fix `AWS::LanguageExtensions` regex for sub removal to handle pseudo parameters (pull #[2812](https://github.com/aws-cloudformation/cfn-lint/pull/2812))

### v0.79.1
###### Features
- Add support for `Fn::ForEach` when using `AWS::LanguageExtensions` (pull #[2801](https://github.com/aws-cloudformation/cfn-lint/pull/2801))

### v0.78.2
###### Features
- Add `test` function to test conditions given a scenario (pull #[2801](https://github.com/aws-cloudformation/cfn-lint/pull/2801))
###### CloudFormation Specifications
- Update CloudFormation specs to `131.0.0` (pull #[2795](https://github.com/aws-cloudformation/cfn-lint/pull/2795))
- Updated `DocumentDBEngineVersion` `AllowedValues` (pull #[2800](https://github.com/aws-cloudformation/cfn-lint/pull/2800))

### v0.78.1
###### Features
- Update rule [E1018](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1018) to flag splitting dynamic references (pull #[2786](https://github.com/aws-cloudformation/cfn-lint/pull/2786))
- New rule [W2533](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2533) to validate lambda zip deployment configuration (pull #[2682](https://github.com/aws-cloudformation/cfn-lint/pull/2682))
- Supporting intrinsic function in `DeletionPolicy` and `UpdateReplacePolicy` (pull #[2784](https://github.com/aws-cloudformation/cfn-lint/pull/2784))
###### CloudFormation Specifications
- Update CloudFormation specs to `130.0.0` (pull #[2783](https://github.com/aws-cloudformation/cfn-lint/pull/2783))
###### Fixes
- Pin `jsonschema` to be under `4.18` (pull #[2792](https://github.com/aws-cloudformation/cfn-lint/pull/2792))
- Fix using `include_experimental` in metadata (pull #[2785](https://github.com/aws-cloudformation/cfn-lint/pull/2785))
- Fix rule [E1024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1024) to better handle conditions (pull #[2780](https://github.com/aws-cloudformation/cfn-lint/pull/2780))
### v1.0.0.a1
###### Features
- Large re-write to migrate from CloudFormation specs to CloudFormation resource provider schemas (pull #[2606](https://github.com/aws-cloudformation/cfn-lint/issues/2606))

### v0.77.10
###### CloudFormation Specifications
- Update CloudFormation specs to `127.0.0` (pull #[2763](https://github.com/aws-cloudformation/cfn-lint/pull/2763))

### v0.77.9
###### CloudFormation Specifications
- Fix an issue with SSM patching (pull #[2765](https://github.com/aws-cloudformation/cfn-lint/pull/2765))

### v0.77.8
###### CloudFormation Specifications
- Update CloudFormation specs to `126.0.0` (pull #[2753](https://github.com/aws-cloudformation/cfn-lint/pull/2753))

### v0.77.7
###### Fixes
- Fix usage of comments and new lines in custom rules(pull #[2757](https://github.com/aws-cloudformation/cfn-lint/pull/2757))

### v0.77.6
###### CloudFormation Specifications
- Update CloudFormation specs to `124.0.0` (pull #[2736](https://github.com/aws-cloudformation/cfn-lint/pull/2736))
- Add `AWS::KMS::Key` to stateful resource list (pull #[2751](https://github.com/aws-cloudformation/cfn-lint/pull/2751))
###### Fixes
- Update [E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3012) documentation changes for more clarity (pull #[2747](https://github.com/aws-cloudformation/cfn-lint/pull/2747))

### v0.77.5
###### CloudFormation Specifications
- Update CloudFormation specs to `121.0.0` (pull #[2723](https://github.com/aws-cloudformation/cfn-lint/pull/2723))

### v0.77.4
###### CloudFormation Specifications
- Update CloudFormation specs to `120.0.0` (pull #[2714](https://github.com/aws-cloudformation/cfn-lint/pull/2714))
###### Fixes
- Fix Conditions logic when checking a condition against a region. Now return True and False when the condition has no basis on region (pull #[2721](https://github.com/aws-cloudformation/cfn-lint/pull/2721))
- Rebuild conditions inside the Template class when doing a Transform (pull #[2721](https://github.com/aws-cloudformation/cfn-lint/pull/2721))

### v0.77.3
###### CloudFormation Specifications
- Update CloudFormation specs to `119.2.0` (pull #[2703](https://github.com/aws-cloudformation/cfn-lint/pull/2703))
###### Fixes
- GetAtt can return objects along with FindInMap (pull #[2709](https://github.com/aws-cloudformation/cfn-lint/pull/2709))

### v0.77.2
###### Features
- Add custom operators for regex, gt, lt (pull #[2694](https://github.com/aws-cloudformation/cfn-lint/pull/2694))
###### CloudFormation Specifications
- Update CloudFormation specs to `119.1.0` (pull #[2698](https://github.com/aws-cloudformation/cfn-lint/pull/2698))

### v0.77.1
###### CloudFormation Specifications
- Update CloudFormation specs to `119.1.0` (pull #[2678](https://github.com/aws-cloudformation/cfn-lint/pull/2678))
- Update allowed values for `AWS::RDS::DBInstance.PerformanceInsightsRetentionPeriod` (pull #[2696](https://github.com/aws-cloudformation/cfn-lint/pull/2696))
###### Fixes
- Update rule [E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001) to evaluate if a resource with a condition is affected by the region (pull #[2691](https://github.com/aws-cloudformation/cfn-lint/pull/2691))

### v0.77.0
###### Features
- Convert from `re` to `regex` (pull #[2643](https://github.com/aws-cloudformation/cfn-lint/pull/2643))
- Implement `IS DEFINED` in custom rules (pull #[2656](https://github.com/aws-cloudformation/cfn-lint/pull/2656))
###### CloudFormation Specifications
- Update CloudFormation specs to `119.0.0` (pull #[2660](https://github.com/aws-cloudformation/cfn-lint/pull/2660))
- Patch `AWS::S3::Bucket.InventoryConfiguration.OptionalFields` to include `ChecksumAlgorithm` (pull #[2666](https://github.com/aws-cloudformation/cfn-lint/pull/2666))
- Patch `AWS::Cognito::UserPool.UserPollTags` to be a map of strings (pull #[2671](https://github.com/aws-cloudformation/cfn-lint/pull/2671))
###### Fixes
- Update SAM translation to substitute for a sub in `CodeUri` (pull #[2661](https://github.com/aws-cloudformation/cfn-lint/pull/2661))
- Update language extensions to validate if a ref is iterable before assuming it is (pull #[2665](https://github.com/aws-cloudformation/cfn-lint/pull/2665))
- Update rule [E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001) to consider a resource level condition when evaluating if the resource type exists (pull #[2668](https://github.com/aws-cloudformation/cfn-lint/pull/2668))
- Update rule [E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001) to validate if a map is actually a map (pull #[2669](https://github.com/aws-cloudformation/cfn-lint/pull/2669))

### v0.76.2
###### CloudFormation Specifications
- Update CloudFormation specs to `118.1.0` (pull #[2644](https://github.com/aws-cloudformation/cfn-lint/pull/2644))

### v0.76.1
###### Fixes
- Fix an issue with Conditions when a `Fn::Equals` has a string that isn't in a Parameters `AllowedValues` (pull #[2649](https://github.com/aws-cloudformation/cfn-lint/pull/2649))

### v0.76.0
###### Features
- Convert conditions to SymPy (pull #[2624](https://github.com/aws-cloudformation/cfn-lint/pull/2624))
- Include tests in sdist (pull #[2630](https://github.com/aws-cloudformation/cfn-lint/pull/2630))
###### CloudFormation Specifications
- Update CloudFormation specs to `117.0.0` (pull #[2642](https://github.com/aws-cloudformation/cfn-lint/pull/2642))
###### Fixes
- Fix SAM templates treated as normal by api (pull #[2646](https://github.com/aws-cloudformation/cfn-lint/pull/2646))

### v0.75.1
###### CloudFormation Specifications
- Update CloudFormation specs to `116.0.0` (pull #[2620](https://github.com/aws-cloudformation/cfn-lint/pull/2620))
- Add string length for `AWS::WAFRegional::RegexPatternSet.RegexPatternStrings` and `AWS::WAFv2::RegexPatternSet.RegularExpressionList` (pull #[2637](https://github.com/aws-cloudformation/cfn-lint/pull/2616), (pull #[2639](https://github.com/aws-cloudformation/cfn-lint/pull/2639))

### v0.75.0
###### Features
- Read the default region from Env Vars (pull #[2618](https://github.com/aws-cloudformation/cfn-lint/pull/2618))
###### Fixes
- Update rule [W2030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2030) and [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) to read `ValueTypes` from `us-east-1` when `CACHED` (pull #[2635](https://github.com/aws-cloudformation/cfn-lint/pull/2635))

### v0.74.3
###### Fixes
- Update rule [W2031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2031), [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031), [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3030), [E3034](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3034), and [E3033](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3033) to read `ValueTypes` from `us-east-1` when `CACHED` (pull #[2628](https://github.com/aws-cloudformation/cfn-lint/pull/2628))

### v0.74.2
###### CloudFormation Specifications
- Update CloudFormation specs to `115.0.0` (pull #[2616](https://github.com/aws-cloudformation/cfn-lint/pull/2616))
###### Fixes
- Fix custom rule inequality comparison (pull #[2614](https://github.com/aws-cloudformation/cfn-lint/pull/2614))
- Restructure the decode module (pull #[2607](https://github.com/aws-cloudformation/cfn-lint/pull/2607))

### v0.74.1
###### CloudFormation Specifications
- Update CloudFormation specs to `114.0.0` (pull #[2601](https://github.com/aws-cloudformation/cfn-lint/pull/2601))
- Remove `AWS::Logs::LogGroup.RetentionInDays` `AllowedValues` (pull #[2604](https://github.com/aws-cloudformation/cfn-lint/pull/2604))

### v0.74.0
###### Features
- Add rule [E3044](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3044) to validate the scheduling strategy for Fargate services (pull #[2559](https://github.com/aws-cloudformation/cfn-lint/pull/2559))
###### CloudFormation Specifications
- Update CloudFormation specs to `113.0.0` (pull #[2591](https://github.com/aws-cloudformation/cfn-lint/pull/2591))
###### Fixes
- Updated condition logic to limit the number of conditions that are processed (pull #[2598](https://github.com/aws-cloudformation/cfn-lint/pull/2598))

### v0.73.2
###### CloudFormation Specifications
- Update CloudFormation specs to `112.0.0` (pull #[2580](https://github.com/aws-cloudformation/cfn-lint/pull/2580))
###### Fixes
- Updated rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) by adding `ItemProcessor` to `Map` (pull #[2577](https://github.com/aws-cloudformation/cfn-lint/pull/2577))
- Relax `networkx` dependency (pull #[2584](https://github.com/aws-cloudformation/cfn-lint/pull/2584))
- Validate sub string checks are strings before running regex in graph and template (pull #[2589](https://github.com/aws-cloudformation/cfn-lint/pull/2589))
- Update SAM transform pre-work to include `DefinitionBody` when `DisableExecuteApiEndpoint` is specified (pull #[2590](https://github.com/aws-cloudformation/cfn-lint/pull/2590))

### v0.73.1
###### CloudFormation Specifications
- Patch back in `TargetRole` for `AWS::RDS::DBProxyEndpoint` (pull #[2581](https://github.com/aws-cloudformation/cfn-lint/pull/2581))

### v0.73.0
###### CloudFormation Specifications
- Update CloudFormation specs to `111.0.0` (pull #[2572](https://github.com/aws-cloudformation/cfn-lint/pull/2572))
- Add region `ap-southeast-4` (pull #[2568](https://github.com/aws-cloudformation/cfn-lint/pull/2568))
- Remove `AWS::RDS::DBCluster` `MasterUsername` and `MasterUserPassword` from Inclusive (pull #[2571](https://github.com/aws-cloudformation/cfn-lint/pull/2571))
###### Fixes
- Update SAM Translator version based on the SAM CLI requirement (pull #[2570](https://github.com/aws-cloudformation/cfn-lint/pull/2570))

### v0.72.10
###### CloudFormation Specifications
- Update CloudFormation specs to `108.0.0` (pull #[2557](https://github.com/aws-cloudformation/cfn-lint/pull/2557))
- Add `AWS::Organizations::Account` to `StatefulResources` (pull #[2560](https://github.com/aws-cloudformation/cfn-lint/pull/2560))
###### Fixes
- Update rule [I3100](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3100) regex family string matching (pull #[2558](https://github.com/aws-cloudformation/cfn-lint/pull/2558))

### v0.72.9
###### CloudFormation Specifications
- Update CloudFormation specs to `107.0.0` (pull #[2546](https://github.com/aws-cloudformation/cfn-lint/pull/2550))

### v0.72.8
###### Features
- Support `Fn::FindInMap` [enhancements](https://github.com/aws-cloudformation/cfn-language-discussion/commit/42cec9ce0d980a0832dc0fd1aed5750980280892?short_path=be2a597#diff-be2a59710611cc501f7361fcff1c335613d5dabb8326ce3ea746f4474f954bc5) when template is declared with `AWS::LanguageExtensions` (pull #[2512](https://github.com/aws-cloudformation/cfn-lint/pull/2512))

### v0.72.7
###### CloudFormation Specifications
- Update CloudFormation specs to `106.0.0` (pull #[2546](https://github.com/aws-cloudformation/cfn-lint/pull/2546))
###### Fixes
- Update rule [E1030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1030) to include `Fn::FindInMap` when using `Fn::Length` (pull #[2547](https://github.com/aws-cloudformation/cfn-lint/pull/2547))
- Update rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to allow a `Fn::GetAtt` for an object (pull #[2548](https://github.com/aws-cloudformation/cfn-lint/pull/2548))
- Update rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to include current task properties (pull #[2549](https://github.com/aws-cloudformation/cfn-lint/pull/2549))

### v0.72.6
###### CloudFormation Specifications
- Update CloudFormation specs to `105.0.0` (pull #[2530](https://github.com/aws-cloudformation/cfn-lint/pull/2530))
###### Fixes
- Use a clean copy of the `cli_value` each time when merging config to avoid leaking config from one template to another (pull #[2536](https://github.com/aws-cloudformation/cfn-lint/pull/2536))

### v0.72.5
###### Features
- Update rule [W1001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1001) to support `Fn::Sub` (pull #[2525](https://github.com/aws-cloudformation/cfn-lint/pull/2525))
###### CloudFormation Specifications
- Update CloudFormation specs to `102.0.0` (pull #[2523](https://github.com/aws-cloudformation/cfn-lint/pull/2523))

### v0.72.4
###### Fixes
- Update `Template` function `get_valid_getatts` to better return None when a property type doesn't exist (pull #[2527](https://github.com/aws-cloudformation/cfn-lint/pull/2527))

### v0.72.3
###### Features
- Update rule [E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015) to support the `AllowedValues` and `AllowedPattern` attributes for `CommaDelimitedList` parameters (pull #[2521](https://github.com/aws-cloudformation/cfn-lint/pull/2521))
###### CloudFormation Specifications
- Update CloudFormation specs to `101.0.0` (pull #[2517](https://github.com/aws-cloudformation/cfn-lint/pull/2517))
- Update `get_valid_getatts` to account for changes in the CloudFormation spec (pull #[2520](https://github.com/aws-cloudformation/cfn-lint/pull/2520))
###### Fixes
- Don't validate rule [I3042](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3042) when using SAM (pull #[2513](https://github.com/aws-cloudformation/cfn-lint/pull/2513))

### v0.72.2
###### CloudFormation Specifications
- Update CloudFormation specs to `100.0.0` (pull #[2493](https://github.com/aws-cloudformation/cfn-lint/pull/2493))
###### Fixes
- Update rule [E1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1011) to merge key validation into one method (pull #[2502](https://github.com/aws-cloudformation/cfn-lint/pull/2502))

### v0.72.1
###### CloudFormation Specifications
- Add `ap-south-2` region (pull #[2503](https://github.com/aws-cloudformation/cfn-lint/pull/2503))
###### Fixes
- Rebuild the graph after doing the transform (pull #[2502](https://github.com/aws-cloudformation/cfn-lint/pull/2502))

### v0.72.0
###### Features
- Add more info into the graph including outputs and parameters(pull #[2452](https://github.com/aws-cloudformation/cfn-lint/pull/2452))
###### CloudFormation Specifications
- Update CloudFormation specs to `99.0.0` (pull #[2486](https://github.com/aws-cloudformation/cfn-lint/pull/2486))
- Add `eu-south-2` region (pull #[2490](https://github.com/aws-cloudformation/cfn-lint/pull/2490))
###### Fixes
- Make sure regex patterns with `\w` are validating against ASCII (pull #[2487](https://github.com/aws-cloudformation/cfn-lint/pull/2487))

### v0.71.1
###### Features
###### CloudFormation Specifications
- Add support for region `eu-central-2` (pull #[2478](https://github.com/aws-cloudformation/cfn-lint/pull/2478))
- Update CloudFormation specs to `97.0.0` (pull #[2475](https://github.com/aws-cloudformation/cfn-lint/pull/2475))

### v0.71.0
###### Features
- Reduce storage on disk by reducing regional specs to only have differences from `us-east-1` spec (pull #[2457](https://github.com/aws-cloudformation/cfn-lint/pull/2457))
###### CloudFormation Specifications
- Update CloudFormation specs to `96.0.0` (pull #[2461](https://github.com/aws-cloudformation/cfn-lint/pull/2461))
###### Fixes
- Fix an issue with junit/pretty formatter/core process to get all rules even on parse failure (pull #[2462](https://github.com/aws-cloudformation/cfn-lint/pull/2462))
- Fix an issue when use stdin to pass a template and cfn-lint with parameters giving `E0000` (pull #[2470](https://github.com/aws-cloudformation/cfn-lint/pull/2470))

### v0.70.1
###### Features
- Add support for Python 3.11 (pull #[2463](https://github.com/aws-cloudformation/cfn-lint/pull/2463))
###### Fixes
- Fix an issue with `--list-rules` failing (pull #[2466](https://github.com/aws-cloudformation/cfn-lint/pull/2466))

### v0.70.0
###### Features
- Add rule [W8003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W8003) to check if `Fn::Equals` will always be true or false (pull #[2426](https://github.com/aws-cloudformation/cfn-lint/pull/2426))
- Allow you to configure how exit codes work (pull #[2436](https://github.com/aws-cloudformation/cfn-lint/pull/2436))
###### CloudFormation Specifications
- Update CloudFormation specs to `95.0.0` (pull #[2440](https://github.com/aws-cloudformation/cfn-lint/pull/2440))
- Remove check for string size of `Lambda::Function.Code.Zipfile` (pull #[2447](https://github.com/aws-cloudformation/cfn-lint/pull/2447))
###### Fixes
- Update rule [E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3012) to validate bad functions (pull #[2441](https://github.com/aws-cloudformation/cfn-lint/pull/2441))
- Update rule [E3016](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3016) to make checks less restrictive (pull #[2453](https://github.com/aws-cloudformation/cfn-lint/pull/2453))

### v0.69.1
###### CloudFormation Specifications
- Updated string max value to `Lambda::Function.Code.Zipfile` to 4MB (pull #[2444](https://github.com/aws-cloudformation/cfn-lint/pull/2444))

### v0.69.0
###### Features
- Update decode of yaml/json to report on all duplicates (pull #[2428](https://github.com/aws-cloudformation/cfn-lint/pull/2428))
###### CloudFormation Specifications
- Patch in `db.serverless` into `AWS::RDS::DBInstance.DBInstanceClass` (pull #[2430](https://github.com/aws-cloudformation/cfn-lint/pull/2430))
- Added string max value to `Lambda::Function.Code.Zipfile` (pull #[2431](https://github.com/aws-cloudformation/cfn-lint/pull/2431))
###### Fixes
- Don't replace location for resource `AWS::Serverless::Application` in SAM transform when its a string (pull #[2425](https://github.com/aws-cloudformation/cfn-lint/pull/2425))

### v0.68.1
###### CloudFormation Specifications
- Patch in `db.serverless` into `AWS::RDS::DBInstance.DBInstanceClass` (pull #[2424](https://github.com/aws-cloudformation/cfn-lint/pull/2424))
- Update CloudFormation specs to `94.0.0` (pull #[2420](https://github.com/aws-cloudformation/cfn-lint/pull/2420))

### v0.68.0
###### Features
- Ability to override location of the finding (pull #[2410](https://github.com/aws-cloudformation/cfn-lint/pull/2410))
###### CloudFormation Specifications
- Patch in `DBClusterResourceId` for as an Attribute of `AWS::RDS::DBCluster` (pull #[2407](https://github.com/aws-cloudformation/cfn-lint/pull/2407))
- Update CloudFormation specs to `93.0.0` (pull #[2409](https://github.com/aws-cloudformation/cfn-lint/pull/2409))
- Update `AllowedPatternRegex` for `AWS::CloudWatch::Alarm.MetricDataQuery.Id`  (pull #[2414](https://github.com/aws-cloudformation/cfn-lint/pull/2414)
- Add GetAtt to AWS::KMS::ReplicaKey.Arn for KmsKey.Arn (pull #[2417](https://github.com/aws-cloudformation/cfn-lint/pull/2417))

### v0.67.0
###### Features
- Support child rules allowing rules to add another rule in their match responses (pull #[2393](https://github.com/aws-cloudformation/cfn-lint/pull/2393))
###### CloudFormation Specifications
- Update CloudFormation specs to `92.0.0` (pull #[2399](https://github.com/aws-cloudformation/cfn-lint/pull/2399))

### v0.66.1
###### CloudFormation Specifications
- Update CloudFormation specs to `91.0.0` (pull #[2392](https://github.com/aws-cloudformation/cfn-lint/pull/2392))
###### Fixes
- Update [E8003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8003), [E1018](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1018), [E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019) to allow `Fn::ToJsonString` inside `Equals`, `Split`, and `Sub` (pull #[2397](https://github.com/aws-cloudformation/cfn-lint/pull/2397))
- Update [I3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3013) to allow https and s3 (pull #[2394](https://github.com/aws-cloudformation/cfn-lint/pull/2394))

### v0.66.0
###### Features
- Update [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to provide a suggestion if the wrong value is close to a correct value (pull #[2387](https://github.com/aws-cloudformation/cfn-lint/pull/2387))
###### CloudFormation Specifications
- Update CloudFormation specs to `90.0.0` (pull #[2376](https://github.com/aws-cloudformation/cfn-lint/pull/2376))
- Add in allowed values for oracle cdb engine types to `AWS::RDS::DBInstance.Engine` (pull #[2381](https://github.com/aws-cloudformation/cfn-lint/pull/2381))
- Add in allowd value `PredictiveScaling` to `AWS::AutoScaling::ScalingPolicy.PolicyType` (pull #[2378](https://github.com/aws-cloudformation/cfn-lint/pull/2378))
###### Fixes
- Update [W3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3002) to validate values aren't already S3 paths (pull #[2382](https://github.com/aws-cloudformation/cfn-lint/pull/2382))
- Update [I3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3013) to not regex check if a function (pull #[2386](https://github.com/aws-cloudformation/cfn-lint/pull/2386))

### v0.65.1
###### CloudFormation Specifications
- Update CloudFormation specs to `89.0.0` (pull #[2366](https://github.com/aws-cloudformation/cfn-lint/pull/2366))
- Add support for `custom` RDS `Engine` types on resource type `AWS::RDS::DBInstance` (pull #[2370](https://github.com/aws-cloudformation/cfn-lint/pull/2370))
- Remove extra spacing in specs reducing overall size (pull #[2371](https://github.com/aws-cloudformation/cfn-lint/pull/2371))
- Update `AllowedValues` for `RetentionInDays` on resource type `AWS::Logs::LogGroup` (pull #[2372](https://github.com/aws-cloudformation/cfn-lint/pull/2372))

### v0.65.0
###### Features
- Add `--force` option on `--update-specs` so cache isn't used (pull #[2334](https://github.com/aws-cloudformation/cfn-lint/pull/2334))
- Add support for Python 3.10 (pull #[2365](https://github.com/aws-cloudformation/cfn-lint/pull/2365))
###### CloudFormation Specifications
- Update CloudFormation specs to `88.0.0` (pull #[2361](https://github.com/aws-cloudformation/cfn-lint/pull/2361))
###### Fixes
- Add in `mypy` testing and do a bunch of cleanup based on the results (pull #[2328](https://github.com/aws-cloudformation/cfn-lint/pull/2328))
- Update rule [I1022](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I1022) to not suggest `Fn::Sub` on complext `Fn::Join`s (pull #[2364](https://github.com/aws-cloudformation/cfn-lint/pull/2364))


### v0.64.1
###### Fixes
- Make `me-central-1` `ExtendedSpecs` a module (pull #[2359](https://github.com/aws-cloudformation/cfn-lint/pull/2359))

### v0.64.0
###### Features
- Update `jsonschema` to be able to use version 3.0 and 4.0 (pull #[2336](https://github.com/aws-cloudformation/cfn-lint/pull/2336))
- Remove support for python 3.6 and add python 3.9 (pull #[2347](https://github.com/aws-cloudformation/cfn-lint/pull/2347))
###### CloudFormation Specifications
- Update CloudFormation specs to `87.0.0` (pull #[2353](https://github.com/aws-cloudformation/cfn-lint/pull/2353))
- Add support for region `me-central-1` (pull #[2351](https://github.com/aws-cloudformation/cfn-lint/pull/2351))
###### Fixes
- Disable the SAM validation checks when transforming a template (pull #[2350](https://github.com/aws-cloudformation/cfn-lint/pull/2350))

### v0.63.2
###### CloudFormation Specifications
- Patch in attributes for `AWS::RDS::DBCluster` (pull #[2344](https://github.com/aws-cloudformation/cfn-lint/pull/2344))

### v0.63.1
###### CloudFormation Specifications
- Update CloudFormation specs to `86.0.0` (pull #[2335](https://github.com/aws-cloudformation/cfn-lint/pull/2335))

### v0.63.0
###### Features
- support for AWS::LanguageExtensions transform features including DeletionPolicy,  UpdateReplacePolicy, Fn::Length and Fn::ToJsonString [docs](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/intrinsic-function-reference.html) (pull #[2339](https://github.com/aws-cloudformation/cfn-lint/pull/2339))
- Add rule [E1030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1030) to validate Fn::Length is configured correctly (pull #[2339](https://github.com/aws-cloudformation/cfn-lint/pull/2339))
- Add rule [E1031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1030) to validate Fn::Length is configured correctly (pull #[2339](https://github.com/aws-cloudformation/cfn-lint/pull/2339))

### v0.62.0
###### Features
- Create new API to allow for easier integration of using cfn-lint as a library [docs](https://github.com/aws-cloudformation/cfn-lint/blob/main/docs/getting_started/integration.md) (pull #[2285](https://github.com/aws-cloudformation/cfn-lint/pull/2285))
###### CloudFormation Specifications
- Update CloudFormation specs to `85.0.0` (pull #[2324](https://github.com/aws-cloudformation/cfn-lint/pull/2324))
- Update Lambda deprecation dates (pull #[2327](https://github.com/aws-cloudformation/cfn-lint/pull/2327))
###### Fixes
- Fix an issue with `RulesCollection` in which configurations would carry over between templates (pull #[2331](https://github.com/aws-cloudformation/cfn-lint/pull/2331))
- Add used rules into `RulesCollection` so we can print all the used rules in JUnit and Pretty formatting (pull #[2330](https://github.com/aws-cloudformation/cfn-lint/pull/2330))
- Update error message on [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) (pull #[2059](https://github.com/aws-cloudformation/cfn-lint/pull/2059))
- Update error description on [E1020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1020) (pull #[2329](https://github.com/aws-cloudformation/cfn-lint/pull/2329))

### v0.61.5
###### CloudFormation Specifications
- Update CloudFormation specs to `83.0.0` (pull #[2316](https://github.com/aws-cloudformation/cfn-lint/pull/2316))
###### Fixes
- Update rule [I3100](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3100) have proper path to resource (pull #[2309](https://github.com/aws-cloudformation/cfn-lint/pull/2309))
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) by removing `AllowedValues` for `AWS::ElasticLoadBalancingV2::LoadBalancer.LoadBalancerAttribute` (pull #[2184](https://github.com/aws-cloudformation/cfn-lint/pull/2184))
- Update rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to include `<CommaDelimitedList` in SSM parameters (pull #[2320](https://github.com/aws-cloudformation/cfn-lint/pull/2320))
- Update rule [I3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3013) to not flag on Aurora instances (pull #[2317](https://github.com/aws-cloudformation/cfn-lint/pull/2317))

### v0.61.4
###### CloudFormation Specifications
- Update CloudFormation specs to `81.1.0` (pull #[2308](https://github.com/aws-cloudformation/cfn-lint/pull/2308))

### v0.61.3
###### CloudFormation Specifications
- Update CloudFormation specs to `81.0.0` (pull #[2306](https://github.com/aws-cloudformation/cfn-lint/pull/2306))
- Add `AWS::EC2::KeyPair` as a `Ref` for the value type `KeyPair` (pull #[2305](https://github.com/aws-cloudformation/cfn-lint/pull/2305))

### v0.61.2
###### CloudFormation Specifications
- Update CloudFormation specs to `78.1.0` (pull #[2292](https://github.com/aws-cloudformation/cfn-lint/pull/2292))
###### Fixes
- Add `utf-8` encoding to all `open` calls (pull #[2298](https://github.com/aws-cloudformation/cfn-lint/pull/2298))

### v0.61.1
###### CloudFormation Specifications
- Update CloudFormation specs to `76.0.0` (pull #[2282](https://github.com/aws-cloudformation/cfn-lint/pull/2282))
###### Fixes
- Suppress `PendingDeprecationWarning` for `pydot` in the `pygraphviz` package (pull #[2289](https://github.com/aws-cloudformation/cfn-lint/pull/2289))
- Update descriptiosn on rule [E1021](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1021), [E1015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1015), [E1016](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1016), [E1020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1020), and [E1017](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1017) (pull #[2284](https://github.com/aws-cloudformation/cfn-lint/pull/2284))
- Update rule [E3033](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3033) to ignore dynamic references for string length (pull #[2281](https://github.com/aws-cloudformation/cfn-lint/pull/2281))

### v0.61.0
###### Features
- New rule [I3100](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3100) to validate new generation instance types are used (pull #[2267](https://github.com/aws-cloudformation/cfn-lint/pull/2267))
###### CloudFormation Specifications
- Update CloudFormation specs to `73.1.0` (pull #[2275](https://github.com/aws-cloudformation/cfn-lint/pull/2275))
- Add `AWS::OpenSearchService::Domain.AccessPolicies` to IAM rules (pull #[2269](https://github.com/aws-cloudformation/cfn-lint/pull/2269))
###### Fixes
- Reduce the calculated scenarios used when conditions match and one condition has many variants (pull #[2277](https://github.com/aws-cloudformation/cfn-lint/pull/2277))
- Update SARIF output to point to the general "Rules" documentation when a rule doesn't specify a `source_url` (pull #[2276](https://github.com/aws-cloudformation/cfn-lint/pull/2276))

### v0.60.1
###### CloudFormation Specifications
- Update CloudFormation specs to `72.0.0` (pull #[2272](https://github.com/aws-cloudformation/cfn-lint/pull/2272))
###### Fixes
- Don't allow regex expressions that result in a warning (pull #[2272](https://github.com/aws-cloudformation/cfn-lint/pull/2272))

### v0.60.0
###### Features
- Move null checks from the parsing engine into rules (pull #[2242](https://github.com/aws-cloudformation/cfn-lint/pull/2242))
- Add rule [E4002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E4002) to validate metadata config (pull #[2242](https://github.com/aws-cloudformation/cfn-lint/pull/2242))
- Update rule [E2001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2001) to error on null values (pull #[2242](https://github.com/aws-cloudformation/cfn-lint/pull/2242))
- Update rule [E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3012) to validate for null values in properties (pull #[2242](https://github.com/aws-cloudformation/cfn-lint/pull/2242))
###### CloudFormation Specifications
- Update CloudFormation specs to `69.0.0` (pull #[2261](https://github.com/aws-cloudformation/cfn-lint/pull/2261))

### v0.59.1
###### CloudFormation Specifications
- Update CloudFormation specs to `66.1.0` (pull #[2255](https://github.com/aws-cloudformation/cfn-lint/pull/2255))
###### Fixes
- Lambda runtime deprecation updates (python3.6) (pull #[2252](https://github.com/aws-cloudformation/cfn-lint/pull/2252))
- Update rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to consider a list as valid JSON (pull #[2253](https://github.com/aws-cloudformation/cfn-lint/pull/2253))

### v0.59.0
###### Features
- Update `aws-sam-translator` to `1.45.0` (pull #[2245](https://github.com/aws-cloudformation/cfn-lint/pull/2245))
- Remove dependency on `six` (pull #[2204](https://github.com/aws-cloudformation/cfn-lint/pull/2204))
- New rule [E3504](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3504) to validate resources with `AWS::Backup::BackupPlan`. The property `DeleteAfterDays` cannot be less than 90 days from `MoveToColdStorageAfterDays` (pull #[2230](https://github.com/aws-cloudformation/cfn-lint/pull/2230))
###### CloudFormation Specifications
- Update CloudFormation specs to `66.0.0` (pull #[2245](https://github.com/aws-cloudformation/cfn-lint/pull/2245))

### v0.58.4
###### CloudFormation Specifications
- Update CloudFormation specs to `61.0.0` (pull #[2232](https://github.com/aws-cloudformation/cfn-lint/pull/2232))
###### Fixes
- Update SAM Transform pre work to add `ImageUri` when using `Image` as `PackageType` in `AWS::Serverless::Function` (pull #[2236](https://github.com/aws-cloudformation/cfn-lint/pull/2236))

### v0.58.3
###### CloudFormation Specifications
- Update CloudFormation specs to `59.0.0` (pull #[2225](https://github.com/aws-cloudformation/cfn-lint/pull/2225))
- Remove allowed values for `AWS::Config::ConfigurationRecorder.ResourceTypes` (pull #[2231](https://github.com/aws-cloudformation/cfn-lint/pull/2231))
###### Fixes
- Wrap creating a YAML map with try/except and create lint error on failure (pull #[2226](https://github.com/aws-cloudformation/cfn-lint/pull/2226))

### v0.58.2
###### CloudFormation Specifications
- Update CloudFormation specs to `58.0.0` (pull #[2217](https://github.com/aws-cloudformation/cfn-lint/pull/2217))
###### Fixes
- [W2506](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2506): Avoid false positives when using a `Ref` against a resource (pull #[2210](https://github.com/aws-cloudformation/cfn-lint/pull/2210))
- [E3502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3502): Blank out functions in JSON size check to prevent false positives (pull #[2222](https://github.com/aws-cloudformation/cfn-lint/pull/2222))

### v0.58.1
###### CloudFormation Specifications
- Update CloudFormation specs to `56.0.0` (pull #[2207](https://github.com/aws-cloudformation/cfn-lint/pull/2207))

### v0.58.0
###### Features
- Update rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to validate that TTL isn't added for Alias records (pull #[2195](https://github.com/aws-cloudformation/cfn-lint/pull/2195))
- Remove imports to `pathlib2` with deprecation of Python 2.7, 3.4, and 3.5 (pull #[2205](https://github.com/aws-cloudformation/cfn-lint/pull/2205))
- Improvements to json parsing code (pull #[2199](https://github.com/aws-cloudformation/cfn-lint/pull/2199))
###### CloudFormation Specifications
- Update CloudFormation specs to `54.0.0` (pull #[2202](https://github.com/aws-cloudformation/cfn-lint/pull/2202))
###### Fixes
- Fix an issue checking values of `false` in custom rules (pull #[2208](https://github.com/aws-cloudformation/cfn-lint/pull/2208))

### v0.57.0
###### Features
- EOL of Python 2.7, 3.4, and 3.5 support (pull #[2195](https://github.com/aws-cloudformation/cfn-lint/pull/2195))
###### CloudFormation Specifications
- Update CloudFormation specs to `53.0.0` (pull #[2196](https://github.com/aws-cloudformation/cfn-lint/pull/2196))
- Fix an issue with rule [E2001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2001) to allow string parameter constraints for all AWS specific types (pull #[2193](https://github.com/aws-cloudformation/cfn-lint/pull/2193))

### v0.56.4
###### CloudFormation Specifications
- Update CloudFormation specs to `52.0.0` (pull #[2188](https://github.com/aws-cloudformation/cfn-lint/pull/2188))
- Add region `ap-southeast-3` (pull #[2192](https://github.com/aws-cloudformation/cfn-lint/pull/2192))

### v0.56.3
###### Features
- Update `aws-sam-translator` to `1.42.0` (pull #[2183](https://github.com/aws-cloudformation/cfn-lint/pull/2183))
###### CloudFormation Specifications
- Update CloudFormation specs to `50.0.0` (pull #[2180](https://github.com/aws-cloudformation/cfn-lint/pull/2180))

### v0.56.2
###### CloudFormation Specifications
- Update CloudFormation specs to `49.0.0` (pull #[2178](https://github.com/aws-cloudformation/cfn-lint/pull/2178))
- Expand `StatefulResources` to include `AWS::OpenSearchService::Domain` (pull #[2179](https://github.com/aws-cloudformation/cfn-lint/pull/2179))
- Add `AWS::EKS::Cluster.ClusterSecurityGroupId` to `GetAtt` list of `AWS::EC2::SecurityGroup.NameOrGroupId` (pull #[2177](https://github.com/aws-cloudformation/cfn-lint/pull/2177))

### v0.56.1
###### CloudFormation Specifications
- Update CloudFormation specs to `48.0.0` (pull #[2170](https://github.com/aws-cloudformation/cfn-lint/pull/2170))
- Add `AWS::OpenSearchService::Domain` to be in the list for `EnableVersionUpgrade` (pull #[2174](https://github.com/aws-cloudformation/cfn-lint/pull/2174))

### v0.56.0
###### Features
- Update `aws-sam-translator` to `1.40.0` (pull #[2165](https://github.com/aws-cloudformation/cfn-lint/pull/2165))
###### CloudFormation Specifications
- Update CloudFormation specs to `47.0.0` (pull #[2164](https://github.com/aws-cloudformation/cfn-lint/pull/2164))
###### Fixes
- Switching logging level for `samtranslator` to `CRITICAL` (pull #[2168](https://github.com/aws-cloudformation/cfn-lint/pull/2168))

### v0.55.0
###### Features
- Adds support for outputting results in SARIF (pull #[2126](https://github.com/aws-cloudformation/cfn-lint/pull/2126))
###### CloudFormation Specifications
- Update CloudFormation specs to `46.0.0` (pull #[2158](https://github.com/aws-cloudformation/cfn-lint/pull/2158))

### v0.54.4
###### CloudFormation Specifications
- Update CloudFormation specs to `45.0.0` (pull #[2153](https://github.com/aws-cloudformation/cfn-lint/pull/2153))
- Add `AWS::DynamoDB::GlobalTable` to `AWS::Lambda::EventSourceMapping.EventSourceArn` (pull #[2151](https://github.com/aws-cloudformation/cfn-lint/pull/2151))
- Expand stateful resource types to include `AWS::SecretsManager::Secret` (pull #[2154](https://github.com/aws-cloudformation/cfn-lint/pull/2154))
###### Fixes
- Add `InstanceRefresh` to allowed values for `SuspendProcesses` in rule [E3016](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3016) (pull #[2160](https://github.com/aws-cloudformation/cfn-lint/pull/2160))
- Strip conditions completely from `CodePipeline` definitions in rule [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) (pull #[2152](https://github.com/aws-cloudformation/cfn-lint/pull/2152))

### v0.54.3
###### Features
- Add exceptions to rule [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) (pull #[2143](https://github.com/aws-cloudformation/cfn-lint/pull/2143))
###### CloudFormation Specifications
- Update CloudFormation specs to `44.0.0` (pull #[2124](https://github.com/aws-cloudformation/cfn-lint/pull/2124))
- Update `AllowedValues` for `AWS::CloudTrail::Trail.DataResourceType` (pull #[2134](https://github.com/aws-cloudformation/cfn-lint/pull/2134))
###### Fixes
- Add support for `Fn::If` inside rule [E1024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1024) (pull #[2140](https://github.com/aws-cloudformation/cfn-lint/pull/2140))
- Update `aws-sam-translator` to `1.39.0` (pull #[2129](https://github.com/aws-cloudformation/cfn-lint/pull/2129))


### v0.54.2
###### CloudFormation Specifications
- Update CloudFormation specs to `41.2.0` (pull #[2119](https://github.com/aws-cloudformation/cfn-python-lint/pull/2119))

### v0.54.1
###### Fixes
- Update `Serverless/ManagedPolicies.json` and create automation to keep it up to date going forward (pull #[2116](https://github.com/aws-cloudformation/cfn-lint/pull/2116))

### v0.54.0
###### Features
- Update default configuration on rule [E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3012) to no be strict (pull #[2103](https://github.com/aws-cloudformation/cfn-lint/pull/2103))
- Add rule [E3043](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3043) to validate nested stack parameters (pull #[2074](https://github.com/aws-cloudformation/cfn-lint/pull/2074))
###### CloudFormation Specifications
- Update CloudFormation specs to `41.0.0` (pull #[2111](https://github.com/aws-cloudformation/cfn-python-lint/pull/2111))
- Add `AWS::KMS::ReplicaKey` as a `Ref`/`GetAtt` for `AWS::KMS::Alias.TargetKeyId` (pull #[2110](https://github.com/aws-cloudformation/cfn-lint/pull/2110))

### v0.53.1
###### CloudFormation Specifications
- Update resource specs to `40.1.0` (pull #[2105](https://github.com/aws-cloudformation/cfn-python-lint/pull/2105))
- `AWS::ElasticLoadBalancingV2::LoadBalancer.LoadBalancerAttribute` `AllowedValues` expansion (pull #[2101](https://github.com/aws-cloudformation/cfn-lint/pull/2101))
###### Fixes
- Fix rule message string formatting for [E3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3013) (pull #[2099](https://github.com/aws-cloudformation/cfn-lint/pull/2099))

### v0.53.0
###### Features
- Update `aws-sam-translator` to `1.38.0` (pull #[2082](https://github.com/aws-cloudformation/cfn-lint/pull/2082))
- Signal the end of life for Python 3.5 (pull #[2052](https://github.com/aws-cloudformation/cfn-lint/pull/2052))
- Allow configuration of top level sections in rule [E1001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1001) (pull #[2090](https://github.com/aws-cloudformation/cfn-lint/pull/2090))
###### CloudFormation Specifications
- Update resource specs to `39.8.0` (pull #[2087](https://github.com/aws-cloudformation/cfn-python-lint/pull/2087))
- Add `StringMax` to `AWS::SNS::Topic.TopicName`, `AWS::IAM::Role.Name`, `AWS::SNS::Topic.TopicName`, `AWS::Lambda::Function` properties `Handler`, `Description`, `FunctionName`, and `AWS::Lambda::LayerVersion` properties `LayerName` (pull #[2089](https://github.com/aws-cloudformation/cfn-lint/pull/2089))
###### Fixes
- Update `RetentionPeriodHours` for `AWS::Kinesis::Stream` to `8760` (pull #[2071](https://github.com/aws-cloudformation/cfn-lint/pull/2071))
- Expand `expanding likely_stateful_resource_types` to include `AWS::DynamoDB::GlobalTable` (pull #[2079](https://github.com/aws-cloudformation/cfn-lint/pull/2079))

### v0.52.0
###### Features
- End support for Python 3.4 (pull #[2048](https://github.com/aws-cloudformation/cfn-lint/pull/2048))
- New rule [I3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3013) to validate retention period settings on applicable resources (pull #[2054](https://github.com/aws-cloudformation/cfn-lint/pull/2054))
###### CloudFormation Specifications
- Update resource specs to `39.3.0` (pull #[2047](https://github.com/aws-cloudformation/cfn-python-lint/pull/2047))
###### Fixes
- Update `ManagedPolicies.json` to include `AWSLambda_FullAccess` and `AWSLambda_ReadOnlyAccess` (pull #[2062](https://github.com/aws-cloudformation/cfn-lint/pull/2062))
- Fix a warning in setuptools with `description-file` needed to be `description_file` (pull #[2051](https://github.com/aws-cloudformation/cfn-lint/pull/2051))
- Update the `schema.json` for `.cfnlintrc` files to have the correct format for `custom_rules` (pull #[2055](https://github.com/aws-cloudformation/cfn-lint/pull/2055))
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to `not` look at `TemplatyBody` since it can be a nested template (pull #[2057](https://github.com/aws-cloudformation/cfn-lint/pull/2057))
- Update rule [E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3012) to think of a list as json (pull #[2067](https://github.com/aws-cloudformation/cfn-lint/pull/2067))

### v0.51.0
###### Features
- A new sub class to make working with `Fn::Sub` easier (pull #[2003](https://github.com/aws-cloudformation/cfn-lint/pull/2003))
###### CloudFormation Specifications
- Update resource specs to `39.1.0` (pull #[2044](https://github.com/aws-cloudformation/cfn-python-lint/pull/2044))
###### Fixes
- Fix an issue with `networkx` package nesting in the graph function (pull #[2035](https://github.com/aws-cloudformation/cfn-lint/pull/2033))
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to only alert when the value found is a parameter or a resource (pull #[2031](https://github.com/aws-cloudformation/cfn-lint/pull/2031))

### v0.50.0
###### Features
- Update rule [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) to validate resource configuration in an IAM policy (pull #[2023](https://github.com/aws-cloudformation/cfn-lint/pull/2023))
- Update `aws-sam-translator` to `1.36.0` (pull #[2027](https://github.com/aws-cloudformation/cfn-lint/pull/2027))
###### CloudFormation Specifications
- Update resource specs to `37.1.0` (pull #[2012](https://github.com/aws-cloudformation/cfn-python-lint/pull/2012))
- Update Lambda EOL for `dotnetcore2.1` (pull #[2015](https://github.com/aws-cloudformation/cfn-lint/pull/2015))
- UPdate Lambda EOL for `nodejs10.x` and `ruby2.5` (pull #[2033](https://github.com/aws-cloudformation/cfn-lint/pull/2033))
###### Fixes
- Fix an issue with rule [E7003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E7003) when a `Fn::Transform` was in a mapping (pull #[2017](https://github.com/aws-cloudformation/cfn-lint/pull/2017))
- Fix an issue when finding duplicate keys where the 2nd error wasn't to the key (pull #[2011](https://github.com/aws-cloudformation/cfn-lint/pull/2011))

### v0.49.2
###### CloudFormation Specifications
- Update resource specs to `36.0.0` (pull #[2001](https://github.com/aws-cloudformation/cfn-python-lint/pull/2001))
- Add Boston, Miami, Houston as local zones (pull #[2002](https://github.com/aws-cloudformation/cfn-python-lint/pull/2002))
###### Fixes
- Update the key regex for rule [E7003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E7003) (pull #[2006](https://github.com/aws-cloudformation/cfn-python-lint/pull/2006))

### v0.49.1
###### CloudFormation Specifications
- Update resource specs to `35.2.0` (pull #[1998](https://github.com/aws-cloudformation/cfn-python-lint/pull/1998))

### v0.49.0
###### CloudFormation Specifications
- Update resource specs to `35.0.0` (pull #[1986](https://github.com/aws-cloudformation/cfn-python-lint/pull/1986))
- Patch in Glue resources into `us-gov-west-1` (pull #[1993](https://github.com/aws-cloudformation/cfn-python-lint/pull/1993))
###### Fixes
- Require pyyaml to be at least `5.4` for versions of Python that support it (pull #[1992](https://github.com/aws-cloudformation/cfn-python-lint/pull/1992))
- Update `aws-sam-translator` dependency to be at least `1.35.0` (pull #[1991](https://github.com/aws-cloudformation/cfn-python-lint/pull/1991))
- Update rule [W1001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1001) to not validate `Globals` when looking at Refs and GetAtts (pull #[1989](https://github.com/aws-cloudformation/cfn-python-lint/pull/1989))

### v0.48.3
###### CloudFormation Specifications
- Update resource specs to `33.0.0` (pull #[1981](https://github.com/aws-cloudformation/cfn-python-lint/pull/1981))
- Remove `AWS::AmazonMQ::Broker.EngineVersion AllowedValues` from manual upkeep based on amount of change (pull #[1975](https://github.com/aws-cloudformation/cfn-python-lint/pull/1975))
###### Fixes
- Update rule [E3502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3502) to convert strings into json before checking the size of the json (pull #[1982](https://github.com/aws-cloudformation/cfn-python-lint/pull/1982))
- Update rule [E2504](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2504) to check for Iops when type is `io1` or `io2` (pull #[1978](https://github.com/aws-cloudformation/cfn-python-lint/pull/1978))

### v0.48.2
###### CloudFormation Specifications
- Update resource specs to `32.0.0` (pull #[1962](https://github.com/aws-cloudformation/cfn-python-lint/pull/1962))
- Add `AWS::Kinesis::StreamConsumer` as a REF for `AWS::Lambda::EventSourceMapping.EventSourceArn` (pull #[1961](https://github.com/aws-cloudformation/cfn-python-lint/pull/1961))
###### Fixes
- Update EOL dates for AWS::Lambda::Function.Runtime used by rule [E2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2531) (pull #[1965](https://github.com/aws-cloudformation/cfn-python-lint/pull/1965))

### v0.48.1
###### CloudFormation Specifications
- Add regex pattern for `AWS::CloudWatch::Alarm.MetricDataQuery` `Id` (pull #[1948](https://github.com/aws-cloudformation/cfn-python-lint/pull/1948))
###### Fixes
- Update update IAM policies to not fail on changing upstream IAM policies (pull #[1954](https://github.com/aws-cloudformation/cfn-python-lint/pull/1954))
- Switch RegexDict to only string match based on if the type is Module (pull #[1956](https://github.com/aws-cloudformation/cfn-python-lint/pull/1956))

### v0.48.0
###### Features
- Allow writing of custom rules in plain text (pull #[1702](https://github.com/aws-cloudformation/cfn-python-lint/pull/1702))
###### CloudFormation Specifications
- Update resource specs to `31.1.0` (pull #[1942](https://github.com/aws-cloudformation/cfn-python-lint/pull/1942))

### v0.47.2
###### CloudFormation Specifications
- Update resource specs to `31.0.0` (pull #[1939](https://github.com/aws-cloudformation/cfn-python-lint/pull/1939))
- Only flag rule [I3042](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3042) when the ARN is inside a `Fn::Sub` (pull #[1928](https://github.com/aws-cloudformation/cfn-python-lint/pull/1928))

### v0.47.1
###### CloudFormation Specifications
- Update resource specs to `30.1.0` (pull #[1936](https://github.com/aws-cloudformation/cfn-python-lint/pull/1936))
- Add `Analytics` to `AWS::CDK::Metadata` (pull #[1937](https://github.com/aws-cloudformation/cfn-python-lint/pull/1937))
- Patch in `Outputs` into `Attributes` for `AWS::ServiceCatalog::CloudFormationProvisionedProduct` (pull #[1934](https://github.com/aws-cloudformation/cfn-python-lint/pull/1934))

### v0.47.0
###### Features
- Add rule [I3042](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3042) to check for hardcoded partitions, account IDs, and regions in an ARN (pull #[1805](https://github.com/aws-cloudformation/cfn-python-lint/pull/1805))
- Allow for merging of list configurations using `--merge-configs` (pull #[1915](https://github.com/aws-cloudformation/cfn-python-lint/pull/1915))
###### CloudFormation Specifications
- Update resource specs to `30.0.0` (pull #[1911](https://github.com/aws-cloudformation/cfn-python-lint/pull/1911))
- Add Kinesis Data Firehose to permitted SNS subscription protocols (pull #[1924](https://github.com/aws-cloudformation/cfn-python-lint/pull/1924))
- Changed DMS endpoint engine name for `DocumentDB` to `docdb` (pull #[1920](https://github.com/aws-cloudformation/cfn-python-lint/pull/1920))
###### Fixes
- Update rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to add `ResultSelector` field to Task, Parallel & Map in step functions (pull #[1912](https://github.com/aws-cloudformation/cfn-python-lint/pull/1912))
- Update rule [E1017](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1017) to add `Fn::Select` to allowed value in index field of `Fn::Select` (pull #[1922](https://github.com/aws-cloudformation/cfn-python-lint/pull/1922))

### v0.46.0
###### CloudFormation Specifications
- Update resource specs to `28.1.0` (pull #[1905](https://github.com/aws-cloudformation/cfn-python-lint/pull/1905))
###### Fixes
- Update `aws-sam-translator` to `1.34.0` (pull #[1910](https://github.com/aws-cloudformation/cfn-python-lint/pull/1910))
- Return two errors when finding duplicates in the decode phase (pull #[1900](https://github.com/aws-cloudformation/cfn-python-lint/pull/1900))

### v0.45.0
###### CloudFormation Specifications
- Get value constraints from AWS CloudFormation registry types (pull #[1867](https://github.com/aws-cloudformation/cfn-python-lint/pull/1867))
- Update resource specs to `28.0.0` (pull #[1899](https://github.com/aws-cloudformation/cfn-python-lint/pull/1899))

### v0.44.7
###### CloudFormation Specifications
- Update resource specs to `27.0.0` (pull #[1892](https://github.com/aws-cloudformation/cfn-python-lint/pull/1892))
###### Fixes
- Fix an issue with rule [E3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3037) when certain types aren't serializable and forcing them to strings (pull #[1887](https://github.com/aws-cloudformation/cfn-python-lint/pull/1887))

### v0.44.6
###### CloudFormation Specifications
- Update resource specs to `26.0.0` (pull #[1884](https://github.com/aws-cloudformation/cfn-python-lint/pull/1884))
###### Fixes
- Fix an issue when directives are checked and resources aren't a dict (pull #[1877](https://github.com/aws-cloudformation/cfn-python-lint/pull/1877))

### v0.44.5
###### CloudFormation Specifications
- Update resource specs to `25.0.0` (pull #[1873](https://github.com/aws-cloudformation/cfn-python-lint/pull/1873))

### v0.44.4
###### Features
- Add support for `AWS::SSO::PermissionSet` `InlinePolicy` to [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) (pull #[1864](https://github.com/aws-cloudformation/cfn-python-lint/pull/1864))
###### CloudFormation Specifications
- Update resource specs to `24.0.0` (pull #[1863](https://github.com/aws-cloudformation/cfn-python-lint/pull/1863))
- Update `AWS::DataBrew::Recipe.Action` `Parameters` `Type` to `Map` (pull #[1871](https://github.com/aws-cloudformation/cfn-python-lint/pull/1871))
###### Fixes
- Fix an issue when we parse a json string in [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) and used the parsed json to append to the location (pull #[1864](https://github.com/aws-cloudformation/cfn-python-lint/pull/1864))


### v0.44.3
###### CloudFormation Specifications
- Update spec files as of 2021.01.08 (pull #[1846](https://github.com/aws-cloudformation/cfn-python-lint/pull/1846))
- Update `AWS::Lambda::Function.MemorySize` to new service limits (pull #[1858](https://github.com/aws-cloudformation/cfn-python-lint/pull/1858))
###### Fixes
- Replace `ContentUri` to a s3 path when doing a SAM transform (pull #[1853](https://github.com/aws-cloudformation/cfn-python-lint/pull/1853))
- Add `RouteSelectionExpression` to exludes on rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) (pull #[1852](https://github.com/aws-cloudformation/cfn-python-lint/pull/1852))
- Remove newlines from parseable format messages (pull #[1854](https://github.com/aws-cloudformation/cfn-python-lint/pull/1854))

### v0.44.2
###### CloudFormation Specifications
- Expand Allowed Values for `AWS::AmazonMQ::Broker.EngineVersion` (pull #[1841](https://github.com/aws-cloudformation/cfn-python-lint/pull/1841))
- Update spec files as of 2020.12.30 (pull #[1831](https://github.com/aws-cloudformation/cfn-python-lint/pull/1831))
- Update `AWS::Lambda::EventSourceMapping.EventSourceArn` to allow `StreamARN` and `ConsumerARN` (pull #[1850](https://github.com/aws-cloudformation/cfn-python-lint/pull/1850))
###### Fixes
- Reinitialize [E3022](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3022) on every template (pull #[1848](https://github.com/aws-cloudformation/cfn-python-lint/pull/1848))
- Update rule [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) to allow for lists in getatt allowed values (pull #[1850](https://github.com/aws-cloudformation/cfn-python-lint/pull/1850))

### v0.44.1
###### Fixes
- Reinitialize the limits in rule [E3021](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3021) (pull #[1834](https://github.com/aws-cloudformation/cfn-python-lint/pull/1834))
- Add `registry_schemas` to be supported in the `.cfnlintrc` (pull #[1836](https://github.com/aws-cloudformation/cfn-python-lint/pull/1836))

### v0.44.0
###### Features
- Cache all rules to speed up reloading rules when scanning multiple templates (pull #[1789](https://github.com/aws-cloudformation/cfn-python-lint/pull/1789))
###### CloudFormation Specifications
- Update FSx Storage Capacity to a minimum of 32 (pull #[#1827](https://github.com/aws-cloudformation/cfn-python-lint/pull/1827))
- Update spec files as of 2012.12.14 (pull #[1821](https://github.com/aws-cloudformation/cfn-python-lint/pull/1821))
###### Fixes
- Loosen version requirements for python package six (pull #[1825](https://github.com/aws-cloudformation/cfn-python-lint/pull/1825))

### v0.43.0
###### Features
- Add support to validate private types from the CloudFormation Registry (pull #[1732](https://github.com/aws-cloudformation/cfn-python-lint/pull/1732))
###### CloudFormation Specifications
- Update allowed values for AWS::DocDB::DBCluster.EngineVersion (pull #[1810](https://github.com/aws-cloudformation/cfn-python-lint/pull/1810))
- Updated specs as of 2020.12.3 (pull #[1804](https://github.com/aws-cloudformation/cfn-python-lint/pull/1804))
###### Fixes
- Fix an issue with RegexDict to return the longest matched value (pull #[1815](https://github.com/aws-cloudformation/cfn-python-lint/pull/1815))
- Fix rule [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) to not fail when using `AWS::ServiceCatalog::CloudFormationProvisionedProduct` `Outputs` (pull #[1809](https://github.com/aws-cloudformation/cfn-python-lint/pull/1809))
- Loosen version constraints on `importlib_resources` (pull #[1808](https://github.com/aws-cloudformation/cfn-python-lint/pull/1808))

### v0.42.0
###### Features
- Add support for modules (pull #[1800](https://github.com/aws-cloudformation/cfn-python-lint/pull/1800) and pull #[1801](https://github.com/aws-cloudformation/cfn-python-lint/pull/1801))
- Colored Output and Pretty Formatting (pull #[1742](https://github.com/aws-cloudformation/cfn-python-lint/pull/1742))
###### CloudFormation Specifications
- Update CloudFormation specs to 21.0.0 (pull #[1799](https://github.com/aws-cloudformation/cfn-python-lint/pull/1799))
###### Fixes
- Patch AWS::EC2::CarrierGateway for Tags (pull #[1790](https://github.com/aws-cloudformation/cfn-python-lint/pull/1790))
- Make sure types are strings before assuming they are (pull #[1791](https://github.com/aws-cloudformation/cfn-python-lint/pull/1791))
- Add all for certain availability zone items (pull #[1798](https://github.com/aws-cloudformation/cfn-python-lint/pull/1798))


### v0.41.0
###### Features
- Remove rules [W2509](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2509), [E2004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2004), [E2505](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2505), [E2510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2510) and move logic to rules [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3030), [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031), and [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) (pull #[1750](https://github.com/aws-cloudformation/cfn-python-lint/pull/1750))
- Remove rule [E2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2530) and move logic to [W2030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W203) and [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3030) (pull #[1749](https://github.com/aws-cloudformation/cfn-python-lint/pull/1749))
- Remove rule [E3028](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3028) and move logic to [E3018](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3018) (pull #[1769](https://github.com/aws-cloudformation/cfn-python-lint/pull/1769))
- Remove rule [E3029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3029) and move logic to [E3018](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3018) (pull #[1770](https://github.com/aws-cloudformation/cfn-python-lint/pull/1770))
- Remove rule [E3024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3024) and move logic to [E3018](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3018) (pull #[1771](https://github.com/aws-cloudformation/cfn-python-lint/pull/1771))
- Update rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to error when a singular function is used when a list is needed (pull #[1773](https://github.com/aws-cloudformation/cfn-python-lint/pull/1773))
- Update dates for Python 2.7 Lambda runtime support (pull #[1777](https://github.com/aws-cloudformation/cfn-python-lint/pull/1777))
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to include more attributes for application load balancers and protocols (pull #[1783](https://github.com/aws-cloudformation/cfn-python-lint/pull/1783) and pull #[1784](https://github.com/aws-cloudformation/cfn-python-lint/pull/1784))
###### CloudFormation Specifications
- Update CloudFormation specs to 20.3.0 (pull #[1781](https://github.com/aws-cloudformation/cfn-python-lint/pull/1781))
- Expand Allowed Values for `AWS::AmazonMQ::Broker` `EngineVersion` (pull #[1778](https://github.com/aws-cloudformation/cfn-python-lint/pull/1778))
###### Fixes
- Update rule [E2529](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2529) to allow for two subscriptions per log group (pull #[1767](https://github.com/aws-cloudformation/cfn-python-lint/pull/1767))
- Allow SAM translation for `AutoPublishAlias` in `Globals` (pull #[1768](https://github.com/aws-cloudformation/cfn-python-lint/pull/1768))
- Allow numbers and booleans when doing a `Fn::Sub` parameter (pull #[1774](https://github.com/aws-cloudformation/cfn-python-lint/pull/1774))


### v0.40.0
###### Features
- Add rule [E3017](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3017) to validate when properties are required based on a value of another property (pull #[1746](https://github.com/aws-cloudformation/cfn-python-lint/pull/1746))
- Add rule [E3018](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3018) to validate when properties are unwanted based on the value of another property (pull #[1759](https://github.com/aws-cloudformation/cfn-python-lint/pull/1759))
- Remove rule [E3040](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3040) and replace with rule [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) (pull #[1754](https://github.com/aws-cloudformation/cfn-python-lint/pull/1754))
- Remove rule [E3023](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3023) and replace with rule [E3017](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3017) (pull #[1758](https://github.com/aws-cloudformation/cfn-python-lint/pull/1758))
###### CloudFormation Specifications
- Update CloudFormation specs to 20.0.0 (pull #[1760](https://github.com/aws-cloudformation/cfn-python-lint/pull/1760))
- Add allowed values for `AWS::Lambda::EventSourceMapping` (pull #[1748](https://github.com/aws-cloudformation/cfn-python-lint/pull/1748))

### v0.39.0
###### Features
- Allow ignoring of [E0000](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E0000) and [E0001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E0001) (pull #[1580](https://github.com/aws-cloudformation/cfn-python-lint/pull/1580))
- Update rule [E3005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3005) to include resource based conditions (pull #[1738](https://github.com/aws-cloudformation/cfn-python-lint/pull/1738))
- Update template limits to new [standards](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cloudformation-limits.html) (pull #[1747](https://github.com/aws-cloudformation/cfn-python-lint/pull/1747))
###### CloudFormation Specifications
- Update CloudFormation specs to 19.0.0 (pull #[1751](https://github.com/aws-cloudformation/cfn-python-lint/pull/1751))
- Add `ap-northeast-2d` to the list of approved Availibility Zones (pull #[1739](https://github.com/aws-cloudformation/cfn-python-lint/pull/1739))
- Add AllowedValues to `AWS::CloudFormation::StackSet.PermissionModel` from botocore (pull #[1741](https://github.com/aws-cloudformation/cfn-python-lint/pull/1741))

### v0.38.0
###### Features
- Expand `likely_stateful_resource_types` for explicit UpdateReplacePolicy/DeletionPolicy rule [I3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3011) to include `AWS::SQS::Queue` (pull #[1736](https://github.com/aws-cloudformation/cfn-python-lint/pull/1736))
###### CloudFormation Specifications
- Update CloudFormation specs to 18.7.0 (pull #[1734](https://github.com/aws-cloudformation/cfn-python-lint/pull/1734))
###### Fixes
- Fix an issue with rule [E3003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3003) to handle `Ref: AWS::Novalue` (pull #[1720](https://github.com/aws-cloudformation/cfn-python-lint/pull/1720))

### v0.37.1
###### CloudFormation Specifications
- Update CloudFormation specs to 18.6.0 (pull #[1726](https://github.com/aws-cloudformation/cfn-python-lint/pull/1726))
- Add `AllowedValues` for `AWS::DMS::Endpoint.EngineName` (pull #[1725](https://github.com/aws-cloudformation/cfn-python-lint/pull/1725))
###### Fixes
- Fix an issue with rule [E2521](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2521) and [E2520](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2520) to handle `Ref: AWS::Novalue` (pull #[1717](https://github.com/aws-cloudformation/cfn-python-lint/pull/1717), #[1719](https://github.com/aws-cloudformation/cfn-python-lint/pull/1719))

### v0.37.0
###### CloudFormation Specifications
- Update CloudFormation specs to 18.5.0 (pull #[1715](https://github.com/aws-cloudformation/cfn-python-lint/pull/1715))
- Get `AllowedValues` from Botocore during `--update-specs` (pull #[1682](https://github.com/aws-cloudformation/cfn-python-lint/pull/1682))
- Add string length requirements for `AWS::Config::ConfigRule.Description` (pull #[1712](https://github.com/aws-cloudformation/cfn-python-lint/pull/1712))
- Patch `AWS::StepFunctions::Activity` to include `Name` and remove `Arn` (pull #[1722](https://github.com/aws-cloudformation/cfn-python-lint/pull/1722))
###### Fixes
- Fix an issue with rule `E3002` to better handle when conditions are used at the root level of a list (pull #[1714](https://github.com/aws-cloudformation/cfn-python-lint/pull/1714))
- Update core node libraries to remove `Ref: AWS::NoValue` from returned properties (pull #[1716](https://github.com/aws-cloudformation/cfn-python-lint/pull/1716))

### v0.36.1
###### CloudFormation Specifications
- Update CloudFormation specs to 18.4.0 (pull #[1707](https://github.com/aws-cloudformation/cfn-python-lint/pull/1707))
- Add `ap-northeast-3` to `scripts/update_specs_services_from_ssm.py` (pull #[1703](https://github.com/aws-cloudformation/cfn-python-lint/pull/1703))

### v0.36.0
###### Features
- Update rule [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) to validate that input artifacts are output artifacts from a previous action and that output artifact names are unique in the pipeline (pull #[1690](https://github.com/aws-cloudformation/cfn-python-lint/pull/1690))
- New rule [E3007](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3007) to validate parameter and resource names are unique (pull #[1698](https://github.com/aws-cloudformation/cfn-python-lint/pull/1698))
###### CloudFormation Specifications
- Update CloudFormation specs to 18.3.0 (pull #[1697](https://github.com/aws-cloudformation/cfn-python-lint/pull/1697))
- Expand `AllowedValues` for `AWS::AmazonMQ::Broker.EngineVersion` and `AWS::Glue::Trigger.Condition.State` (pull #[1680](https://github.com/aws-cloudformation/cfn-python-lint/pull/1680), #[1681](https://github.com/aws-cloudformation/cfn-python-lint/pull/1681))
###### Fixes
- Expand `templated_exceptions` property types that require package command for rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) and [W3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3002) (pull #[1684](https://github.com/aws-cloudformation/cfn-python-lint/pull/1684))
- Pin pyrsistent to `0.16.0` with Python versions less than `3.5` (pull #[1693](https://github.com/aws-cloudformation/cfn-python-lint/pull/1693))
- Fix an issue with SSM Spec patching that resulted in resource `PropertyTypes` not being added to the spec patches (pull #[1696](https://github.com/aws-cloudformation/cfn-python-lint/pull/1696))
- Update directives to use the resource name key as the start (pull #[1692](https://github.com/aws-cloudformation/cfn-python-lint/pull/1692))

### v0.35.1
###### CloudFormation Specifications
- Update CloudFormation specs to 18.1.0 (pull #[1671](https://github.com/aws-cloudformation/cfn-python-lint/pull/1671))
- Expand `AllowedValues` for `AWS::CloudFront::Distribution.MinimumProtocolVersion`, `AWS::Config::ConfigurationRecorder.ResourceTypes`, and `AWS::Glue::Connection.ConnectionInput.ConnectionType` (pull #[1661](https://github.com/aws-cloudformation/cfn-python-lint/pull/1661), #[1664](https://github.com/aws-cloudformation/cfn-python-lint/pull/1664), #[1673](https://github.com/aws-cloudformation/cfn-python-lint/pull/1673))
- Add localzone `us-west-2-lax-1b` (pull #[1670](https://github.com/aws-cloudformation/cfn-python-lint/pull/1670))
###### Fixes
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to include `routing.http.desync_mitigation_mode` (pull #[1660](https://github.com/aws-cloudformation/cfn-python-lint/pull/1660))
- Update excludes for rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to include `ResponseMappingTemplate` (pull #[1667](https://github.com/aws-cloudformation/cfn-python-lint/pull/1667))
- Update rule [E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019) and [E1010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1010) to handle resource attributes of type `Map` (pull #[1659](https://github.com/aws-cloudformation/cfn-python-lint/pull/1659))

### v0.35.0
###### CloudFormation Specifications
- Update CloudFormation specs to 17.0.0 (pull #[1653](https://github.com/aws-cloudformation/cfn-python-lint/pull/1653))
- Fix ElasticMapReduce and ManagedBlockchain InstanceType patching (pull #[1654](https://github.com/aws-cloudformation/cfn-python-lint/pull/1654))
- Include a regex pattern to check MetricValue is either a number or starts with `$` (pull #[1647](https://github.com/aws-cloudformation/cfn-python-lint/pull/1647))
- Add more types to `AWS::ApplicationAutoScaling::ScalingPolicy.PredefinedMetricSpecification.PredefinedMetricType` (pull #[1652](https://github.com/aws-cloudformation/cfn-python-lint/pull/1652))
- Add more values to `AWS::Lambda::Function.Runtime` (pull #[1651](https://github.com/aws-cloudformation/cfn-python-lint/pull/1651) and pull #[1649](https://github.com/aws-cloudformation/cfn-python-lint/pull/1649))
- Add more values to `AWS::Budgets::Budget.BudgetType` (pull #[1643](https://github.com/aws-cloudformation/cfn-python-lint/pull/1643))
###### Fixes
- Update rule [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) to convert int or float to string before doing an allowed pattern match on it (pull #[1647](https://github.com/aws-cloudformation/cfn-python-lint/pull/1647))
- Add exceptions to rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) (pull #[1646](https://github.com/aws-cloudformation/cfn-python-lint/pull/1646) and pull #[1648](https://github.com/aws-cloudformation/cfn-python-lint/pull/1648))
- Update rule [E8003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8003) to look for string based parameters (pull #[1640](https://github.com/aws-cloudformation/cfn-python-lint/pull/1640))

### v0.34.1
###### CloudFormation Specifications
- Update CloudFormation specs to 16.3.0 (pull #[1635](https://github.com/aws-cloudformation/cfn-python-lint/pull/1635))
###### Fixes
- Update rule [E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001) to catch when Resource `Type` is not a string (pull #[1631](https://github.com/aws-cloudformation/cfn-python-lint/pull/1631))
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to handle `${}` in Step Function State Machines and Definition Substitutions (pull #[1628](https://github.com/aws-cloudformation/cfn-python-lint/pull/1628))
- Update rule [W4002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W4002) to only look at `Ref` and `Sub` (pull #[1627](https://github.com/aws-cloudformation/cfn-python-lint/pull/1627))

### v0.34.0
###### Features
- Add rule [W4002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W4002) that checks if `Metadata` references a `NoEcho` parameter (pull #[1613](https://github.com/aws-cloudformation/cfn-python-lint/pull/1613))
###### CloudFormation Specifications
- Update CloudFormation specs to 16.1.0 (pull #[1622](https://github.com/aws-cloudformation/cfn-python-lint/pull/1622))
- Remove `AWS::EC2::LaunchTemplate.BlockDeviceMapping` from `OnlyOne` (pull #[1617](https://github.com/aws-cloudformation/cfn-python-lint/pull/1617))
- Add more `AllowedValues` to `AWS::Glue::Trigger.Predicate.Logical` (pull #[1616](https://github.com/aws-cloudformation/cfn-python-lint/pull/1616))
- Add more `AllowedValues` to `AWS::ApplicationAutoScaling::ScalingPolicy.PredefinedMetricSpecification.PredefinedMetricType` (pull #[1604](https://github.com/aws-cloudformation/cfn-python-lint/pull/1604))
- Add more `AllowedValues` to `AWS::S3::Bucket.TopicConfiguration.Event` (pull #[1606](https://github.com/aws-cloudformation/cfn-python-lint/pull/1606))
- Add more `AllowedValues` to `AWS::EC2::CapacityReservation.InstancePlatform` (pull #[1605](https://github.com/aws-cloudformation/cfn-python-lint/pull/1605))
- Fix an issue for applying `AllowedValues` to `AWS::RDS::DBInstance MonitoringInterval` and `PerformanceInsightsRetentionPeriod` (pull #[1607](https://github.com/aws-cloudformation/cfn-python-lint/pull/1607))
- Fix an issue for applying `Maximum` and `Minimum` to `AWS::ElasticLoadBalancingV2::ListenerRule.Priority` (pull #[1608](https://github.com/aws-cloudformation/cfn-python-lint/pull/1608))
###### Fixes
- Update rule [E3503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3503) to not fail on if ValidationDomain or DomainName aren't present (pull #[1620](https://github.com/aws-cloudformation/cfn-python-lint/pull/1620))

### v0.33.2
###### Features
- Upgrade SAM Translator to v1.25.0 (pull #[1594](https://github.com/aws-cloudformation/cfn-python-lint/pull/1594))
###### CloudFormation Specifications
- Update CloudFormation specs to 15.3.0 (pull #[1600](https://github.com/aws-cloudformation/cfn-python-lint/pull/1600))
###### Fixes
- Update rule [E3401](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3401) to not fail on Apex records (pull #[1599](https://github.com/aws-cloudformation/cfn-python-lint/pull/1599))

### v0.33.1
###### CloudFormation Specifications
- Update CloudFormation specs to 15.1.0 (pull #[1593](https://github.com/aws-cloudformation/cfn-python-lint/pull/1593))
- Add additional allowed values for `AWS::SecretsManager::SecretTargetAttachment.TargetType` (pull #[1573](https://github.com/aws-cloudformation/cfn-python-lint/pull/1573))
- Add property types for `AvailabilityZone` in the `AWS::DMS::ReplicationInstance` and `AWS::EC2::Subnet` resources (pull #[1585](https://github.com/aws-cloudformation/cfn-python-lint/pull/1585))
- Expand allowed values for `AWS::CodeBuild::Project.Environment.Type` (pull #[1589](https://github.com/aws-cloudformation/cfn-python-lint/pull/1589))
###### Fixes
- Update rule [E2004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2004) to not check AllowedValues when the Type is `AWS::SSM::Parameter::Value<String>` (pull #[1571](https://github.com/aws-cloudformation/cfn-python-lint/pull/1571))
- Update Transform logic to not update DefinitionUri to S3 when not using DefinitionUri originally (pull #[1576](https://github.com/aws-cloudformation/cfn-python-lint/pull/1576))

### v0.33.0
###### Features
- Upgrade SAM Translator to v1.24.0 (pull #[1562](https://github.com/aws-cloudformation/cfn-python-lint/pull/1562))
- Warning messages for Python 3.4 and 2.7 (pull #[1337](https://github.com/aws-cloudformation/cfn-python-lint/pull/1337))
- Add `--output-file` parameter to output the results into a file (pull #[1511](https://github.com/aws-cloudformation/cfn-python-lint/pull/1511))
- Remove usage of jsonpointer (pull #[1546](https://github.com/aws-cloudformation/cfn-python-lint/pull/1546))
- Add rule [E3042](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3042) that checks AWS::ECS::TaskDefinition.ContainerDefinition has at least one essential container (pull #[1548](https://github.com/aws-cloudformation/cfn-python-lint/pull/1548))
###### CloudFormation Specifications
- Update CloudFormation specs to 14.4.0 (pull #[1555](https://github.com/aws-cloudformation/cfn-python-lint/pull/1555))
- Add allowed patterns and values for properties in `AWS::S3::Bucket.InventoryConfiguration` (pull #[1551](https://github.com/aws-cloudformation/cfn-python-lint/pull/1551))
###### Fixes
- Update Transform logic to support local files for the state machine defintion (pull #[1562](https://github.com/aws-cloudformation/cfn-python-lint/pull/1562))

### v0.32.1
###### Features
- Adding [`Hooks`](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/blue-green.html) template section to rule [E1001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1001) (pull #[1543](https://github.com/aws-cloudformation/cfn-python-lint/pull/1543))

### v0.32.0
###### Features
- New rule [E3041](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3041) to check if `HostedZoneName` is a super domain for `Name` (pull #[1483](https://github.com/aws-cloudformation/cfn-python-lint/pull/1483))
- Update SAM Translator dependency to `1.23.0` (pull #[1536](https://github.com/aws-cloudformation/cfn-python-lint/pull/1536))
- Move Template and Runner classes into their own files (pull #[1523](https://github.com/aws-cloudformation/cfn-python-lint/pull/1523))
###### CloudFormation Specifications
- Update CloudFormation specs to 14.3.0 (pull #[1538](https://github.com/aws-cloudformation/cfn-python-lint/pull/1538))
- Add instance type allowed values to ElastiCache, Elasticsearch, ElasticMapReduce, ManagedBlockchain, GameLift, and AppStream (pull #[1535](https://github.com/aws-cloudformation/cfn-python-lint/pull/1535) and #[1541](https://github.com/aws-cloudformation/cfn-python-lint/pull/1541))

### v0.31.1
###### Fixes
- Exempting resource types [AWS::Serverless transform](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/transform-aws-serverless.html) creates that violated rule [W3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3011) (pull #[1529](https://github.com/aws-cloudformation/cfn-python-lint/pull/1529))

### v0.31.0
###### Features
- Add support for `.cfnlintrc.yaml` and `.cfnlintrc.yml` (pull #[1504](https://github.com/aws-cloudformation/cfn-python-lint/pull/1504))
- Add JUnit XML output format (pull #[1506](https://github.com/aws-cloudformation/cfn-python-lint/pull/1506))
###### CloudFormation Specifications
- Update CloudFormation specs to 14.2.0 (pull #[1526](https://github.com/aws-cloudformation/cfn-python-lint/pull/1526))
- Update `AWS::AutoScaling::LaunchConfiguration` `SecurityGroups` to support GroupID and Names (pull #[1505](https://github.com/aws-cloudformation/cfn-python-lint/pull/1505))
- Add min max and allowed values for multiple WAFv2 rate rules `Limit` rules (pull #[1507](https://github.com/aws-cloudformation/cfn-python-lint/pull/1507))

### v0.30.1
###### Features
- Add the ability to specify a config file using parameter `--config-file` (pull #[1462](https://github.com/aws-cloudformation/cfn-python-lint/pull/1462))
- Speed up `--update-specs` to not download files if they haven't updated (pull #[1383](https://github.com/aws-cloudformation/cfn-python-lint/pull/1383))
###### CloudFormation Specifications
- Add region `eu-south-1` (pull #[1496](https://github.com/aws-cloudformation/cfn-python-lint/pull/1496))
- Add region `af-south-1` (pull #[1494](https://github.com/aws-cloudformation/cfn-python-lint/pull/1494))
- Update CloudFormation specs to 14.0.0 (pull #[1494](https://github.com/aws-cloudformation/cfn-python-lint/pull/1494))
- Add new Config supported types `AWS::SecretsManager::Secret` and `AWS::SNS::Topic` (pull #[1492](https://github.com/aws-cloudformation/cfn-python-lint/pull/1492))
###### Fixes
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to have an exception for `RequestMappingTemplate` in AppSync (pull #[1488](https://github.com/aws-cloudformation/cfn-python-lint/pull/1488))
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to have an exception for `ConnectionID` in API Gateway (pull #[1493](https://github.com/aws-cloudformation/cfn-python-lint/pull/1493))

### v0.29.6
###### CloudFormation Specifications
- Update Lambda runtimes to support `dotnetcore3.1` (pull #[1469](https://github.com/aws-cloudformation/cfn-python-lint/pull/1469))
- Update DMS Engine approved values with multiple items (pull #[1472](https://github.com/aws-cloudformation/cfn-python-lint/pull/1472))
- Add description allowed value regex to `AWS::EC2::SecurityGroup` Ingress/Egress (pull #[1476](https://github.com/aws-cloudformation/cfn-python-lint/pull/1476))
- Update CloudFormation specs to 13.0.0 (pull #[1480](https://github.com/aws-cloudformation/cfn-python-lint/pull/1480))
###### Fixes
- Set `importlib_resources` to 1.4 for all Pythons except 3.4 (pull #[1479](https://github.com/aws-cloudformation/cfn-python-lint/pull/1479))

### v0.29.5
###### CloudFormation Specifications
- Update CloudFormation specs to 12.3.0 (pull #[1464](https://github.com/aws-cloudformation/cfn-python-lint/pull/1464))
###### Fixes
- Fix an issue when including `cfn-lint` and needing `networkx` (pull #[1458](https://github.com/aws-cloudformation/cfn-python-lint/issues/1458))

### v0.29.4
###### Features
- Add `--build-graph` parameter to create a graph of dependencies (pull #[1411](https://github.com/aws-cloudformation/cfn-python-lint/pull/1411))
###### CloudFormation Specifications
- Update CloudFormation specs to 12.1.0 (pull #[1455](https://github.com/aws-cloudformation/cfn-python-lint/pull/1455))
###### Fixes
- Add `found unknown escape character` to start of err problem to determine when to use json parsing (pull #[1454](https://github.com/aws-cloudformation/cfn-python-lint/pull/1454))

### v0.29.3
###### CloudFormation Specifications
- Update CloudFormation specs to 12.0.0 (pull #[1448](https://github.com/aws-cloudformation/cfn-python-lint/pull/1448))
###### Fixes
- Add region `ca-central-1d` (pull #[1447](https://github.com/aws-cloudformation/cfn-python-lint/pull/1447))

### v0.29.2
###### Fixes
- Update exceptions in rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to include `BuildSpec` (pull #[1444](https://github.com/aws-cloudformation/cfn-python-lint/pull/1444))

### v0.29.1
###### Features
- Switch DB Instance Engine check from [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3030) to [E3040](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3040) so the comparison is case insensitive (pull #[1441](https://github.com/aws-cloudformation/cfn-python-lint/pull/1441))
###### CloudFormation Specifications
- Update CloudFormation specs to 11.6.0 (pull #[1433](https://github.com/aws-cloudformation/cfn-python-lint/pull/1433))
- Add `ruby2.7` to supported list of ruby runtimes (pull #[1436](https://github.com/aws-cloudformation/cfn-python-lint/pull/1436))
###### Fixes
- Update regex in rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to be more optimal and not hang on large strings (pull #[1430](https://github.com/aws-cloudformation/cfn-python-lint/pull/1430))

### v0.29.0
###### Features
- Update SAM Translator package to 1.21.0 (pull #[1406](https://github.com/aws-cloudformation/cfn-python-lint/pull/1406))
- Update rule [E3027](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3027) to check that either Day of Month or Day of Week is a question mark (pull #[1405](https://github.com/aws-cloudformation/cfn-python-lint/pull/1405))
- New rule [E3029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3029) to check `AWS::RDS::DBInstance` `Aurora` databases don't have certain properties (pull #[1409](https://github.com/aws-cloudformation/cfn-python-lint/pull/1409))
- Build a resource graph for checking circular dependencies (pull #[1391](https://github.com/aws-cloudformation/cfn-python-lint/pull/1391))
###### CloudFormation Specifications
- Update Exclusive and Only One specs to include additional rules around Security Group Rules (pull #[1407](https://github.com/aws-cloudformation/cfn-python-lint/pull/1407))
- Update CloudFormation specs to 11.5.0 (pull #[1416](https://github.com/aws-cloudformation/cfn-python-lint/pull/1416))
- Patch spec so that TTL is Long on Route53 Change Record Sets (pull #[1417](https://github.com/aws-cloudformation/cfn-python-lint/pull/1417))

### v0.28.4
###### CloudFormation Specifications
- Update CloudFormation specs to 11.4.0 (pull #[1403](https://github.com/aws-cloudformation/cfn-python-lint/pull/1403))
###### Fixes
- Properly display yaml parse errors when the error was a tab (pull #[1402](https://github.com/aws-cloudformation/cfn-python-lint/pull/1402))

### v0.28.3
###### Features
- Define an initial Docker file (pull #[1361](https://github.com/aws-cloudformation/cfn-python-lint/pull/1361))
###### CloudFormation Specifications
- Update CloudFormation specs to 11.2.0 (pull #[1390](https://github.com/aws-cloudformation/cfn-python-lint/pull/1390))
- Add allowed values for `AWS::RDS::DBInstance` `Engine` (pull #[1398](https://github.com/aws-cloudformation/cfn-python-lint/pull/1398))
###### Fixes
- Update rule [E3039](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3039) to properly filter down attributes before checking values (pull #[1392](https://github.com/aws-cloudformation/cfn-python-lint/pull/1392))
- Update rule [E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019) to not join GetAtt if they aren't strings (pull #[1389](https://github.com/aws-cloudformation/cfn-python-lint/pull/1389))
- Consolidate region and spec information into singular item (pull #[1357](https://github.com/aws-cloudformation/cfn-python-lint/pull/1357))

### v0.28.2
###### CloudFormation Specifications
- Update CloudFormation specs to 11.1.0 (pull #[1380](https://github.com/aws-cloudformation/cfn-python-lint/pull/1380))
- Patch specs from updated SSM and pricing data as of 2020.02.21 (pull #[1380](https://github.com/aws-cloudformation/cfn-python-lint/pull/1380))
- Update AWS Config supported types to those active on 2020.02.20 (pull #[1378](https://github.com/aws-cloudformation/cfn-python-lint/pull/1378))
###### Fixes
- Update condition logic to return dict_node instead of the standard dict node (pull #[1375](https://github.com/aws-cloudformation/cfn-python-lint/pull/1375))
- Fix `--update-specs` on Windows to have the appropriate seperator (pull #[1371](https://github.com/aws-cloudformation/cfn-python-lint/pull/1371))
- Update the documentation for `--update-documentation` (pull #[1374](https://github.com/aws-cloudformation/cfn-python-lint/pull/1374))

### v0.28.1
###### Features
- Add option to disable [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) using a regex pattern on the variable name (pull #[1362](https://github.com/aws-cloudformation/cfn-python-lint/pull/1362))
###### Fixes
- Update decode node class to pass back an empty list when default is None and the key doesn't exist (pull #[1364](https://github.com/aws-cloudformation/cfn-python-lint/pull/1364))

### v0.28.0
###### Features
- Add rule [E3028](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3028) to check that `ScalingConfiguration` is only specified with Aurora databases (pull #[1338](https://github.com/aws-cloudformation/cfn-python-lint/pull/1338))
- Add rule [E3039](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3039) to check that `AttributeDefinitions` match `KeySchemas` (pull #[1284](https://github.com/aws-cloudformation/cfn-python-lint/pull/1284))
###### CloudFormation Specifications
- Add `AFTER_7_DAYS` to `TransitionToIA` as accepted value (pull #[1352](https://github.com/aws-cloudformation/cfn-python-lint/pull/1352))
- Update CloudFormation specs to 11.0.0 (pull #[1355](https://github.com/aws-cloudformation/cfn-python-lint/pull/1355))
- Patch specs from updated SSM and pricing data as of 2020.02.15 (pull #[1356](https://github.com/aws-cloudformation/cfn-python-lint/pull/1356))

### v0.27.5
###### Features
- Add scripts to build an offline installer (pull #[1307](https://github.com/aws-cloudformation/cfn-python-lint/pull/1307))
###### CloudFormation Specifications
- Update CloudFormation specs to 10.5.0 (pull #[1347](https://github.com/aws-cloudformation/cfn-python-lint/pull/1347))
- Patch specs from updated SSM and pricing data as of 2020.02.09 (pull #[1348](https://github.com/aws-cloudformation/cfn-python-lint/pull/1348))

### v0.27.4
###### Features
- Add Python 3.8 support (pull #[1334](https://github.com/aws-cloudformation/cfn-python-lint/pull/1334))
- Add more resources to rule [I3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3011) (pull #[1331](https://github.com/aws-cloudformation/cfn-python-lint/pull/1331))
###### CloudFormation Specifications
- Patch specs from updated SSM service data as of 2020.01.30 (pull #[1339](https://github.com/aws-cloudformation/cfn-python-lint/pull/1339))
- Patch more wafv2 resources (pull #[1343](https://github.com/aws-cloudformation/cfn-python-lint/pull/1343))
###### Fixes
- Pin version of jsonpatch for Python 3.4 (pull #[1336](https://github.com/aws-cloudformation/cfn-python-lint/pull/1336))

### v0.27.3
###### CloudFormation Specifications
- Update CloudFormation specs to 10.4.0 (pull #[1330](https://github.com/aws-cloudformation/cfn-python-lint/pull/1330))

### v0.27.2
###### Fixes
- Update rule [E3026](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3026) to better check for condition scenarios and not fail (pull #[1327](https://github.com/aws-cloudformation/cfn-python-lint/pull/1327))

### v0.27.1
###### CloudFormation Specifications
- Update CloudFormation patches to include pricing and SSM data from 2020.01.20 (pull #[1322](https://github.com/aws-cloudformation/cfn-python-lint/pull/1322))
###### Fixes
- Update rule [E6001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6001) to allow `Fn::Transform` (pull #[1321](https://github.com/aws-cloudformation/cfn-python-lint/pull/1321))

### v0.27.0
###### Features
- Add additional configuration checks to rule [E2001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2001) (pull #[1301](https://github.com/aws-cloudformation/cfn-python-lint/pull/1301))
- Add additional configuration checks to rule [E6001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6001) (pull #[1301](https://github.com/aws-cloudformation/cfn-python-lint/pull/1301))
- Move `Export` `Name` required from `Outputs` in rule [E6002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6002) to [E6001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6001) (pull #[1301](https://github.com/aws-cloudformation/cfn-python-lint/pull/1301))
- Move checking for list in `Outputs` `Value` in rule [E6003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6003) to [E6001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6001) (pull #[1301](https://github.com/aws-cloudformation/cfn-python-lint/pull/1301))
- Add rules [I1002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I1002), [I1003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I1003), [I2010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I2010), [I2011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I2011), [I2012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I2012), [I3010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3010), [I3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3011), [I6010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I6010), [I6011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I6011), [I6012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I6012), [I7010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I7010), [I7011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I7011), [I7012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I7012) to alert when approaching limits (pull #[1271](https://github.com/aws-cloudformation/cfn-python-lint/pull/1271))
###### CloudFormation Specifications
- Update CloudFormation specs to 10.3.0 (pull #[1317](https://github.com/aws-cloudformation/cfn-python-lint/pull/1317))
- Patch wafV2 Resources in the CloudFormation spec (pull #[1313](https://github.com/aws-cloudformation/cfn-python-lint/pull/1313))
###### Fixes
- Update rules [E6001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6001), [E6002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6002), [E6003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6003) to filter out unneeded columns when processing conditions (pull #[1316](https://github.com/aws-cloudformation/cfn-python-lint/pull/1316))
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to allow for exlusions in `NotResource` (pull #[1315](https://github.com/aws-cloudformation/cfn-python-lint/pull/1315))
- Update rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to check for string types before doing regex (pull #[1311](https://github.com/aws-cloudformation/cfn-python-lint/pull/1311))

### v0.26.3
###### Features
- Add extra attributes to rules [E1024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1024), [E3027](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3027), [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) (pull #[1272](https://github.com/aws-cloudformation/cfn-python-lint/pull/1272))
###### CloudFormation Specifications
- Move `AWS::S3::Bucket.RoutingRuleCondition` properties from OnlyOne to AtLeastOne (pull #[1283](https://github.com/aws-cloudformation/cfn-python-lint/pull/1283))
- Add `AWS::SSM::Parameter.Value` to the `AWS::EC2::VPC.Id` type (pull #[1288](https://github.com/aws-cloudformation/cfn-python-lint/pull/1288))
- Add `CNAME` as an allowed value to `ServiceDiscoveryDnsType` (pull #[1296](https://github.com/aws-cloudformation/cfn-python-lint/pull/1296))
- Patch `AWS::WAFv2::RegexPatternSet.RegularExpressionList` removing extra layer (pull #[1300](https://github.com/aws-cloudformation/cfn-python-lint/pull/1300))
- Add `LambdaProvisionedConcurrencyUtilization` as allowed value to Application Autoscaling Metric (pull #[1303](https://github.com/aws-cloudformation/cfn-python-lint/pull/1303))
- Add some exclusive attributes to `AWS::CloudWatch::Alarm` for `Metrics` and `Threshold` (pull #[1306](https://github.com/aws-cloudformation/cfn-python-lint/pull/1306))
###### Fixes
- pyyaml has ended support for Python 3.4.  Pin pyyaml to version 5.2 for Python 3.4 (pull #[1290](https://github.com/aws-cloudformation/cfn-python-lint/pull/1290))
- Convert from using imp to importlib for python 3.x (pull #[1292](https://github.com/aws-cloudformation/cfn-python-lint/pull/1292))

### v0.26.2
###### Features
- Update `aws-sam-translator` to `1.19.1` (pull #[1275](https://github.com/aws-cloudformation/cfn-python-lint/pull/1275))
###### CloudFormation Specifications
- Update CloudFormation specs to 10.2.0 (pull #[1273](https://github.com/aws-cloudformation/cfn-python-lint/pull/1273))
- Update EOL dates for Python 2.7 (pull #[1270](https://github.com/aws-cloudformation/cfn-python-lint/pull/1270))
###### Fixes
- Update rule [W3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3011) /[I3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3011)  to include resource path in message (pull #[1266](https://github.com/aws-cloudformation/cfn-python-lint/pull/1266))

### v0.26.1
###### Features
- New rule [I3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3011) to check stateful resources have a set UpdateReplacePolicy/DeletionPolicy (pull #[1232](https://github.com/aws-cloudformation/cfn-python-lint/pull/1232))
###### CloudFormation Specifications
- Update CloudFormation specs to 10.1.0 (pull #[1255](https://github.com/aws-cloudformation/cfn-python-lint/pull/1255))
- Add `ALLOW_` values to `ExplicitAuthFlows` (pull #[1261](https://github.com/aws-cloudformation/cfn-python-lint/pull/1261))
###### Fixes
- Update rule [W3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3011) to ignore W3011 if explicit DeletionPolicy/UpdateReplacePolicy value is Delete (pull #[1253](https://github.com/aws-cloudformation/cfn-python-lint/pull/1253))
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to not alert when looking at Parameters (pull #[1256](https://github.com/aws-cloudformation/cfn-python-lint/pull/1256))
- Update rule [E2504](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2504) to allow for ephemeral(0-23) (pull #[1260](https://github.com/aws-cloudformation/cfn-python-lint/pull/1260))

### v0.26.0
###### Features
- Created a new `mandatory-checks` parameter to require rules to be reported on and not ignored (pull #[1243](https://github.com/aws-cloudformation/cfn-python-lint/pull/1243))
- Allow using modules when doing `append-rules` (pull #[1216](https://github.com/aws-cloudformation/cfn-python-lint/pull/1216))
- Add support for the new zone `us-west-2-lax-1a` (pull #[1241](https://github.com/aws-cloudformation/cfn-python-lint/pull/1241))
###### CloudFormation Specifications
- Update CloudFormation specs to 10.0.0 (pull #[1247](https://github.com/aws-cloudformation/cfn-python-lint/pull/1247))
###### Fixes
- Update rule [E8001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8001) to allow for `Condition` (pull #[1246](https://github.com/aws-cloudformation/cfn-python-lint/pull/1246))

### v0.25.7
###### CloudFormation Specifications
- Update pricing and services from 2019.12.02 (pull #[1237](https://github.com/aws-cloudformation/cfn-python-lint/pull/1237))
- Update to specs to 9.1.1 (pull #[1237](https://github.com/aws-cloudformation/cfn-python-lint/pull/1237))
###### Fixes
- `EnableVersionUpgrade` added to the recognized values for `UpdatePolicy` (pull #[1231](https://github.com/aws-cloudformation/cfn-python-lint/pull/1231))
- Include `pathlib2` in python 3.4 requirements (pull #[1236](https://github.com/aws-cloudformation/cfn-python-lint/pull/1236))
- Look at the top level Condition operator (pull #[1235](https://github.com/aws-cloudformation/cfn-python-lint/pull/1235))
- Include more testing for using cfn-lint as a module (pull #[1234](https://github.com/aws-cloudformation/cfn-python-lint/pull/1234))

### 0.25.5
###### CloudFormation Specifications
- Update CloudFormation specs to 9.1.0 (pull #[1224](https://github.com/aws-cloudformation/cfn-python-lint/pull/1224))
- Add Allowed Pattern to Bucket Names (pull #[1208](https://github.com/aws-cloudformation/cfn-python-lint/pull/1208))
###### Fixes
- Update rule [E2001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2001) to look for required properties (pull #[1227](https://github.com/aws-cloudformation/cfn-python-lint/pull/1227))
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to allow `routing.http.drop_invalid_header_fields.enabled` for application load balancers (pull #[1220](https://github.com/aws-cloudformation/cfn-python-lint/pull/1220))
- Update rule [E1028](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1028) to check that Fn::If value is a list of length 3 (pull #[1226](https://github.com/aws-cloudformation/cfn-python-lint/pull/1226))

### 0.25.3
###### CloudFormation Specifications
- Change DocDB allowed EngineVersion value to 3.6.0 (pull #[1213](https://github.com/aws-cloudformation/cfn-python-lint/pull/1213))
###### Fixes
- Update rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to handle nested IFs when looking at lists (pull #[1212](https://github.com/aws-cloudformation/cfn-python-lint/pull/1212))
- Update rule [W2501](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2501) to only look at a Resource Properties (pull #[1214](https://github.com/aws-cloudformation/cfn-python-lint/pull/1214))

### 0.25.2
###### CloudFormation Specifications
- Add capacityOptimized to spot fleet allocation strategy (pull #[1200](https://github.com/aws-cloudformation/cfn-python-lint/pull/1200))
- Update Lambda runtime options to be valid as of 2019.11.19 (pull #[1204](https://github.com/aws-cloudformation/cfn-python-lint/pull/1204))

### 0.25.1
###### CloudFormation Specifications
- Update allowed values for AWS Config types (pull #[1197](https://github.com/aws-cloudformation/cfn-python-lint/pull/1197))
- Update CloudFormation specs to 8.1.0 (pull #[1197](https://github.com/aws-cloudformation/cfn-python-lint/pull/1197))

### 0.25.0
###### Features
- Add rule [I1022](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I1022) to recommend Sub over Join when join is using empty delimiter (pull #[1067](https://github.com/aws-cloudformation/cfn-python-lint/pull/1067))
- Remove setuptools requirement (pull #[1188](https://github.com/aws-cloudformation/cfn-python-lint/pull/1188))
###### CloudFormation Specifications
- Update Lambda runtime versions EOL date (pull #[1180](https://github.com/aws-cloudformation/cfn-python-lint/pull/1180))
- Update CloudFormation specs to 8.0.0 (pull #[1187](https://github.com/aws-cloudformation/cfn-python-lint/pull/1187))
- Update Pricing and SSM data to 2019.11.08 (pull #[1187](https://github.com/aws-cloudformation/cfn-python-lint/pull/1187))
###### Fixes
- Update rule [W2501](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2501) to include more properties to validate security of a parameter (pull #[1181](https://github.com/aws-cloudformation/cfn-python-lint/pull/1181))
- Fix YAML parsing to not fail on merging and aliases (pull #[1182](https://github.com/aws-cloudformation/cfn-python-lint/pull/1182))
- Fix an issue with SAM when CORS is present in pre-transformed template (pull #[1185](https://github.com/aws-cloudformation/cfn-python-lint/pull/1185))
- Update rule [W7001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W7001) to look at pre-transformed FindInMaps (pull #[1186](https://github.com/aws-cloudformation/cfn-python-lint/pull/1186))

### 0.24.8
###### CloudFormation Specifications
- Update CloudFormation specs to 7.2.0 (pull #[1177](https://github.com/aws-cloudformation/cfn-python-lint/pull/1177))
- Update Pricing and SSM data to 2019.11.01 (pull #[1177](https://github.com/aws-cloudformation/cfn-python-lint/pull/1177))

### 0.24.7
###### CloudFormation Specifications
- Patch in Tags for SNS Topics (pull #[1174](https://github.com/aws-cloudformation/cfn-python-lint/pull/1174))
- Update Pricing and SSM data to 2019.10.31 (pull #[1175](https://github.com/aws-cloudformation/cfn-python-lint/pull/1175))
###### Fixes
- Consolidate PSEUDOPARAMS into cfnlint.helpers (pull #[1172](https://github.com/aws-cloudformation/cfn-python-lint/pull/1172))

### 0.24.6
###### Features
- Update SAM Translator to 1.15.1 (pull #[1166](https://github.com/aws-cloudformation/cfn-python-lint/pull/1166))

### 0.24.5
###### CloudFormation Specifications
- Update CloudFormation specs to 7.1.0 (pull #[1163](https://github.com/aws-cloudformation/cfn-python-lint/pull/1163))
- Update Pricing and SSM data to 2019.10.21 (pull #[1163](https://github.com/aws-cloudformation/cfn-python-lint/pull/1163))
###### Fixes
- Update rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to support parameters inside a map type (pull #[1164](https://github.com/aws-cloudformation/cfn-python-lint/pull/1164))
- Update rule [E2510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2510) to allow SSM parameter types for CIDR blocks (pull #[1162](https://github.com/aws-cloudformation/cfn-python-lint/pull/1162))

### 0.24.4
###### CloudFormation Specifications
- Update CloudFormation specs to 6.3.0 (pull #[1155](https://github.com/aws-cloudformation/cfn-python-lint/pull/1155))
- Update Pricing and SSM data to 2019.10.05 (pull #[1155](https://github.com/aws-cloudformation/cfn-python-lint/pull/1155))
- Update Update CloudWatch alarm comparison operators (pull #[1154](https://github.com/aws-cloudformation/cfn-python-lint/pull/1154))
###### Fixes
- Update rule [E1022](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1022) to allow lists in custom resources (pull #[1151](https://github.com/aws-cloudformation/cfn-python-lint/pull/1151))

### 0.24.3
###### Features
- Add link to updated IntelliJ integration (pull #[1138](https://github.com/aws-cloudformation/cfn-python-lint/pull/1138))
- Add link to emacs integration (pull #[1118](https://github.com/aws-cloudformation/cfn-python-lint/pull/1118))
###### CloudFormation Specifications
- Update CloudFormation specs to 6.2.0 (pull #[1145](https://github.com/aws-cloudformation/cfn-python-lint/pull/1145))
- Update Pricing and SSM data to 2019.09.28 (pull #[1145](https://github.com/aws-cloudformation/cfn-python-lint/pull/1145))
- Remove manual patches that are no longer needed (pull #[1146](https://github.com/aws-cloudformation/cfn-python-lint/pull/1146))
- Update CloudFormation spec links for a few regions that using old links (pull #[1148](https://github.com/aws-cloudformation/cfn-python-lint/pull/1148))
###### Fixes
- Update rule [E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001) to allow `DeletionPolicy` and `UpdateReplacePolicy` to be allowed on all resources (pull #[1139](https://github.com/aws-cloudformation/cfn-python-lint/pull/1139))
- Update rule [W2030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2030) to not check Paramter default values when using a Resource Condition (pull #[1140](https://github.com/aws-cloudformation/cfn-python-lint/pull/1140))
- Update rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to allow new types in Step Functions (pull #[1143](https://github.com/aws-cloudformation/cfn-python-lint/pull/1143))

### 0.24.2
###### CloudFormation Specifications
- Add missing values for LifecyclePolicy API (pull #[1128](https://github.com/aws-cloudformation/cfn-python-lint/pull/1128))
- Update CloudFormation specs to 6.1.0 (pull #[1134](https://github.com/aws-cloudformation/cfn-python-lint/pull/1134))
- Update Pricing and SSM data to 2019.09.20 (pull #[1134](https://github.com/aws-cloudformation/cfn-python-lint/pull/1134))
###### Fixes
- Update [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029)
to include cognito-identity keys to list of excluded resourse when checking if Fn sub is needed (pull #[1136](https://github.com/aws-cloudformation/cfn-python-lint/pull/1136))

### 0.24.1
###### CloudFormation Specifications
- Update CloudFormation specs to 6.0.0 (pull #[1126](https://github.com/aws-cloudformation/cfn-python-lint/pull/1126))
###### Fixes
- Update AWS::SQS::Queue.ReceiveMessageWaitTimeSeconds to allow 0 value (pull #[1123](https://github.com/aws-cloudformation/cfn-python-lint/pull/1123))
- AWS::EC2::SecurityGroup.Description StringMin and StringMax should be integers (pull #[1125](https://github.com/aws-cloudformation/cfn-python-lint/pull/1125))
- AWS::ApiGateway::GatewayResponse.ResponseType typo (pull #[1126](https://github.com/aws-cloudformation/cfn-python-lint/pull/1126))

### 0.24.0
###### Features
- Move rule classes from cfnlint into cfnlint.rules (pull #[1098](https://github.com/aws-cloudformation/cfn-python-lint/pull/1098))
###### CloudFormation Specifications
- Update IAM policies as of 2019.09.03 (pull #[1120](https://github.com/aws-cloudformation/cfn-python-lint/pull/1120))
- Update CloudFormation specs from pricing and SSM data as of 2019.09.03 (pull #[1120](https://github.com/aws-cloudformation/cfn-python-lint/pull/1120))
- Add a lot of min/max values to the specs (pull #[1110](https://github.com/aws-cloudformation/cfn-python-lint/pull/1110) and pull #[1116](https://github.com/aws-cloudformation/cfn-python-lint/pull/1116))
###### Fixes
- Add me-south-1 to supported regions (pull #[1113](https://github.com/aws-cloudformation/cfn-python-lint/pull/1113))
- Fix an issue where the spec file was referencing instance profiles for Glue Resources (pull #[1114](https://github.com/aws-cloudformation/cfn-python-lint/pull/1114))

### 0.23.5
###### CloudFormation Specifications
- Switch AWS Batch SpotIamFleetRole to Role Arn (pull #[1111](https://github.com/aws-cloudformation/cfn-python-lint/pull/1111))

### 0.23.4
###### CloudFormation Specifications
- Update CloudFormatin specs to 5.3.0 (pull #[1108](https://github.com/aws-cloudformation/cfn-python-lint/pull/1108))
- Update CloudFormatin specs from pricing and SSM data on 2019.08.22 (pull #[1104](https://github.com/aws-cloudformation/cfn-python-lint/pull/1104))
- Add 416 to the CloudFront Error Codes (pull #[1100](https://github.com/aws-cloudformation/cfn-python-lint/pull/1100))
- Move a lot of types into separate files (pull #[1074](https://github.com/aws-cloudformation/cfn-python-lint/pull/1074))
###### Fixes
- Don't fail getting directives when resources are malformed (pull #[1099](https://github.com/aws-cloudformation/cfn-python-lint/pull/1099))

### 0.23.3
###### CloudFormation Specifications
- Add me-east-1 CloudFormation spec (pull #[1095](https://github.com/aws-cloudformation/cfn-python-lint/pull/1095))
- Update CloudFormatin specs to 5.1.0 (pull #[1093](https://github.com/aws-cloudformation/cfn-python-lint/pull/1093))
- Update spec patching from SSM and pricing to 2019.08.13 (pull #[1093](https://github.com/aws-cloudformation/cfn-python-lint/pull/1093))
###### Fixes
- Remove requests and switch to urllib(2) (pull #[1093](https://github.com/aws-cloudformation/cfn-python-lint/pull/1093))
- Fix rule [E3003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3003) to not fail when running into a basic property in the CloudFormation spec (pull #[1096](https://github.com/aws-cloudformation/cfn-python-lint/pull/1096))

### 0.23.2
###### CloudFormation Specifications
- Update CloudFormation spec to version 5.0.0 (pull #[1087](https://github.com/aws-cloudformation/cfn-python-lint/pull/1087))
- Remove Ref check from IAM Policy Name (pull #[1087](https://github.com/aws-cloudformation/cfn-python-lint/pull/1087))

### 0.23.1
###### Fixes
- Fix an issue where anything piped into cfn-lint would result in ignoring the templates parameter (pull #[1081](https://github.com/aws-cloudformation/cfn-python-lint/pull/1081))

### 0.23.0
###### Features
- Add support for regions cn-north-1 and cn-northwest-1 (pull #[1051](https://github.com/aws-cloudformation/cfn-python-lint/pull/1051))
- Add rule [E3027](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3027) to validate the format of AWS Event ScheduleExpression (pull #[1028](https://github.com/aws-cloudformation/cfn-python-lint/pull/1028))
- Update SAM Translator support to release 1.13.0 (pull #[1054](https://github.com/aws-cloudformation/cfn-python-lint/pull/1054))
- Extend rule [W2509](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2509) and [E2004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2004) to check for more types of CIDR properties (pull #[1058](https://github.com/aws-cloudformation/cfn-python-lint/pull/1058))
- Add Availability Zones for me-south-1 region (pull #[1070](https://github.com/aws-cloudformation/cfn-python-lint/pull/1070))
- Update README to document using cfn-lint with github actions (pull #[1072](https://github.com/aws-cloudformation/cfn-python-lint/pull/1072))
###### CloudFormation Specifications
- Restructure some of the patching to make organization easier (pull #[1030](https://github.com/aws-cloudformation/cfn-python-lint/pull/1030))
- Update specs from pricing and SSM data as of 2019.08.01 (pull #[1078](https://github.com/aws-cloudformation/cfn-python-lint/pull/1078))
- Remove IAM::User Tags and move IAM::Role Tag support to regions where it works (pull #[1077](https://github.com/aws-cloudformation/cfn-python-lint/pull/1077))
###### Fixes
- Apply SAM Transform when template Transforms are a list (pull #[1056](https://github.com/aws-cloudformation/cfn-python-lint/pull/1056))
- Fix an issue where templates provided via stdin where not getting linted (pull #[1060](https://github.com/aws-cloudformation/cfn-python-lint/pull/1060))
- Fix rule [E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015) to convert integers to string when testing min/max length (pull #[1063](https://github.com/aws-cloudformation/cfn-python-lint/pull/1063))
- Update excludes for [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to include TopicRulePayload (pull #[1066](https://github.com/aws-cloudformation/cfn-python-lint/pull/1066))

### 0.22.4
###### Features
- Add ALL_REGIONS option for -r flag (pull #[1026](https://github.com/aws-cloudformation/cfn-python-lint/pull/1026))
###### CloudFormation Specifications
- Add SSM parameter type values to [E2510](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2510) (pull #[1036](https://github.com/aws-cloudformation/cfn-python-lint/pull/1036))
- Add allowed values for AWS::IAM Resources (pull #[1027](https://github.com/aws-cloudformation/cfn-python-lint/pull/1027))
- Update CloudFormation spec to version 4.3.0 (pull #[1048](https://github.com/aws-cloudformation/cfn-python-lint/pull/1048))
- Update specs from pricing and SSM data as of 2019.07.25
###### Fixes
- Removed duplicate from list of Availability Zones (pull #[1035](https://github.com/aws-cloudformation/cfn-python-lint/pull/1035))
- Fixed example regex in CIDR rule (pull #[1029](https://github.com/aws-cloudformation/cfn-python-lint/pull/1029))
- Support for Serverless transform when it's in a list of one Transforms (pull #[1042](https://github.com/aws-cloudformation/cfn-python-lint/pull/1042))
- Don't fail rules that include a Transform (pull #[1041](https://github.com/aws-cloudformation/cfn-python-lint/pull/1041))
- Don't fail when AWS::NoValue used when we're looking for a list (pull #[1039](https://github.com/aws-cloudformation/cfn-python-lint/pull/1039))
- Fixed [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to support AWS::NoValue (pull #[1038](https://github.com/aws-cloudformation/cfn-python-lint/pull/1038))
- Added FindInMap as valid function within Fn::Cidr (pull #[1034](https://github.com/aws-cloudformation/cfn-python-lint/pull/1034))

### 0.22.3
###### CloudFormation Specifications
- Patch in `AWS::SageMaker::CodeRepository` to the CloudFormation spec (issue #[1005](https://github.com/aws-cloudformation/cfn-python-lint/issues/1005))
- Patch in Tags into IAM Roles and Users (issue #[1015](https://github.com/aws-cloudformation/cfn-python-lint/issues/1015))
- Update CloudFormation spec to version 4.2.0 (pull #[1023](https://github.com/aws-cloudformation/cfn-python-lint/pull/1023))
- Update specs from pricing and SSM data as of 2019.07.13
###### Fixes
- Add more Availability Zones (pull #[1021](https://github.com/aws-cloudformation/cfn-python-lint/pull/1021))

### 0.22.2
###### CloudFormation Specifications
- Patch in `AWS::Cognito::UserPool` resource information for `ap-south-1` and `ap-southeast-1` (issue #[1002](https://github.com/aws-cloudformation/cfn-python-lint/issues/1002))
- Remove manual patching for `AWS::Backup::BackupPlan` resource information and fix a few spec issues (pull #[1006](https://github.com/aws-cloudformation/cfn-python-lint/pull/1006))
- Fix a few spec regex patterns that were missing escapes of `-` inside `[]` (issue #[997](https://github.com/aws-cloudformation/cfn-python-lint/issues/997))
- Update pricing script to include bare metal instance types (issue #[998](https://github.com/aws-cloudformation/cfn-python-lint/issues/998))
- Create a regex pattern for IAM Policy Names (issue #[996](https://github.com/aws-cloudformation/cfn-python-lint/issues/996))
- Patch CloudFormation specs from SSM data on 2019.07.10
###### Fixes
- Fix a warning when loading resources using a `\` in the prefix (issue #[1009](https://github.com/aws-cloudformation/cfn-python-lint/issues/1009))

### 0.22.1
###### CloudFormation Specifications
- Add `INSTANCE` to `DLMPolicyResourceType` allowed values (pull #[995](https://github.com/aws-cloudformation/cfn-python-lint/pull/995))
- Update specs from weird 4.1.0 release (pull #[994](https://github.com/aws-cloudformation/cfn-python-lint/pull/994))
- Update instance types and patches from SSM to date 2019.07.04 (pull #[1001](https://github.com/aws-cloudformation/cfn-python-lint/pull/1001))
- Add all the allowed values of the AWS::EFS Resources (pull #[990](https://github.com/aws-cloudformation/cfn-python-lint/pull/990))
###### Fixes
- Fix an issue where rules were being loaded twice (pull #[980](https://github.com/aws-cloudformation/cfn-python-lint/pull/980))
- Fix an issue with rule [E1010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1010) to split GetAtt strings into two values (issue #[986](https://github.com/aws-cloudformation/cfn-python-lint/issues/986))
- Update rules [E8004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8004), [E8003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8003), [E8005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8005), and [E8006](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8006) to not flag functions used in Service Catalog rules section (issue #[979](https://github.com/aws-cloudformation/cfn-python-lint/issues/979))
- Patched testing for Lambda Runtime EOL and end dates to test as if a specific date (pull #[999](https://github.com/aws-cloudformation/cfn-python-lint/pull/999))

### 0.22.0
###### CloudFormation Specifications
- Update specs to 4.1.0
- Added LaunchTemplateId/LaunchTemplateName of the AutoScalingGroup to the OnlyOne
- Patch resource AWS::EC2::LaunchTemplate property TagSpecifications
- Add AWS::EC2::LaunchTemplate property to LaunchTemplateName min/max/pattern
- Add AWS::EC2::LaunchTemplate allowed values for the ResourceType property
- Remove/Add services to region tables based on SSM endpoints
###### Fixes
- Update JsonSchem to 3.0 to support the new version 1.12.0 of aws-sam-translator
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to allow NLBs to use UDP
- Update rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to include many special characters for DNS records
- Sort filenames when getting a bunch of templates from a folder
- Fix typos in the integration documentation

### 0.21.6
###### Features
- Remove rule [W2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2507) and use rule [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) instead
- Remove rule [W2508](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2508) and use rule [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) instead
###### CloudFormation Specifications
- Update specs to 3.4.0
- Add all the allowed values of the AWS::ECS Resources.
- Update CloudFormation Spec to include the Backup Resources
- Add Cognito RefreshTokenValidity number limits
###### Fixes
- Fix copy-paste typo in Not function check
- Don't fail when conditions are used with parameters and allowed values
- More IAM Resource exceptions for Sub Needed check

### 0.21.5
###### Features
- Update rule [E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001) to validate that a Resource Condition is a string
###### CloudFormation Specifications
- Add all the allowed values of the AWS::EC2 CapacityReservation Resources
- Update Launch Configuration IamInstanceProfile to support Ref or GetAtt to an IAM Instance Profile
###### Fixes
- Fix `lessthan` type in a bunch of rules
- Update rule [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) to handle intrinsics when testing the values for `Effect`
- Fix rule [E8002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8002) to not error when the Condition isn't a string

### 0.21.4
###### Features
- Include more resource types in [W3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W30307)
###### CloudFormation Specifications
- Add Resource Type `AWS::CDK::Metadata`
###### Fixes
- Uncap requests dependency in setup.py
- Check Join functions have lists in the correct sections
- Pass a parameter value for AutoPublishAlias when doing a Transform
- Show usage examples when displaying the help

### 0.21.3
###### Fixes
- Support dumping strings for datetime objects when doing a Transform

### 0.21.2
###### CloudFormation Specifications
- Update CloudFormation specs to 3.3.0
- Update instance types from pricing API as of 2019.05.23

### 0.21.1
###### Features
- Add `Info` logging capability and set the default logging to `NotSet`
###### Fixes
- Only do rule logging (start/stop/time) when the rule is going to be called
- Update rule [E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019) to allow `Fn::Transform` inside a `Fn::Sub`
- Update rule [W2001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2001) to not break when `Fn::Transform` inside a `Fn::Sub`
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to allow conditions to be used and to not default to `network` load balancer when an object is used for the Load Balancer type

### 0.21.0
###### Features
- New rule [E3038](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3038) to check if a Serverless resource includes the appropriate Transform
- New rule [E2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2531) to validate a Lambda's runtime against the deprecated dates
- New rule [W2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2531) to validate a Lambda's runtime against the EOL dates
- Update rule [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) to include updates to Code Pipeline capabilities
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to include checking of values for load balancer attributes
###### CloudFormation Specifications
- Update CloudFormation specs to 3.2.0
- Update instance types from pricing API as of 2019.05.20
###### Fixes
- Include setuptools in setup.py requires

### 0.20.3
###### CloudFormation Specifications
- Update instance types from pricing API as of 2019.05.16
###### Fixes
- Update [E7001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E7001) to allow float/doubles for mapping values
- Update [W1020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1020) to check pre-transformed Fn::Sub(s) to determine if a Sub is needed
- Pin requests to be below or equal to 2.21.0 to prevent issues with botocore

### 0.20.2
###### Features
- Add support for List<String> Parameter types
###### CloudFormation Specifications
- Add allowed values for AWS::EC2 EIP, FlowLog, CustomerGateway, DHCPOptions, EC2Fleet
- Create new property type for Security Group IDs or Names
- Add new Lambda runtime environment for NodeJs 10.x
- Move AWS::ServiceDiscovery::Service Health checks from Only One to Exclusive
- Update Glue Crawler Role to take an ARN or a name
- Remove PrimitiveType from MaintenanceWindowTarget Targets
- Add Min/Max values for Load Balancer Ports to be between 1-65535
###### Fixes
- Include License file in the pypi package to help with downstream projects
- Filter out dynamic references from rule [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) and [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3030)
- Convert Python linting and Code Coverage from Python 3.6 to 3.7

### 0.20.1
###### Fixes
- Update rule [E8003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8003) to support more functions inside a Fn::Equals

### 0.20.0
###### Features
- Allow a rule's exception to be defined in a [resource's metadata](https://github.com/aws-cloudformation/cfn-python-lint/#resource-based-metadata)
- Add rule [configuration capabilities](https://github.com/aws-cloudformation/cfn-python-lint/#configure-rules)
- Update rule [E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3012) to allow for non strict property checking
- Add rule [E8003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8003) to test Fn::Equals structure and syntax
- Add rule [E8004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8004) to test Fn::And structure and syntax
- Add rule [E8005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8005) to test Fn::Not structure and syntax
- Add rule [E8006](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8006) to test Fn::Or structure and syntax
- Include Path to error in the JSON output
- Update documentation to describe how to install cfn-lint from brew
###### CloudFormation Specifications
- Update CloudFormation specs to version 3.0.0
- Add new region ap-east-1
- Add list min/max and string min/max for CloudWatch Alarm Actions
- Add allowed values for EC2::LaunchTemplate
- Add allowed values for EC2::Host
- Update allowed values for Amazon MQ to include 5.15.9
- Add AWS::Greengrass::ResourceDefinition to GreenGrass supported regions
- Add AWS::EC2::VPCEndpointService to all regions
- Update AWS::ECS::TaskDefinition ExecutionRoleArn to be a IAM Role ARN
- Patch spec files for SSM MaintenanceWindow to look for Target and not Targets
- Update ManagedPolicyArns list size to be 20 which is the hard limit.  10 is the soft limit.
###### Fixes
- Fix rule [E3033](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3033) to check the string size when the string is inside a list
- Fix an issue in which AWS::NotificationARNs was not a list
- Add AWS::EC2::Volume to rule [W3010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3010)
- Fix an issue with [W2001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2001) where SAM translate would remove the Ref to a parameter causing this error to falsely trigger
- Fix rule [W3010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3010) to not error when the availability zone is 'all'

### 0.19.1
###### Fixes
- Fix core Condition processing to support direct Condition in another Condition
- Fix the W2030 to check numbers against string allowed values

### 0.19.0
###### Features
- Add NS and PTR Route53 record checking to rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020)
- New rule [E3050](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3050) to check if a Ref to IAM Role has a Role path of '/'
- New rule [E3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3037) to look for duplicates in a list that doesn't support duplicates
- New rule [I3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3037) to look for duplicates in a list when duplicates are allowed
###### CloudFormation Specifications
- Add Min/Max values to AWS::ElasticLoadBalancingV2::TargetGroup HealthCheckTimeoutSeconds
- Add Max JSON size to AWS::IAM::ManagedPolicy PolicyDocument
- Add allowed values for AWS::EC2 SpotFleet, TransitGateway, NetworkAcl
NetworkInterface, PlacementGroup, and Volume
- Add Min/max values to AWS::Budgets::Budget.Notification Threshold
- Update RDS Instance types by database engine and license definitions using the pricing API
- Update AWS::CodeBuild::Project ServiceRole to support Role Name or ARN
- Update AWS::ECS::Service Role to support Role Name or ARN
###### Fixes
- Update [E3025](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3025) to support the new structure of data in the RDS instance type json
- Update [E2540](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2540) to remove all nested conditions from the object
- Update [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2540) to not do strict type checking
- Update [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to support conditions nested in the record sets
- Update [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) to better handle CloudFormation sub stacks with different GetAtt formats

### 0.18.1
###### CloudFormation Specifications
- Update CloudFormation Specs to 2.30.0
- Fix IAM Regex Path to support more character types
- Update AWS::Batch::ComputeEnvironment.ComputeResources InstanceRole to reference an
InstanceProfile or GetAtt the InstanceProfile Arn
- Allow VPC IDs to Ref a Parameter of type String
###### Fixes
- Fix [E3502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3502) to check the size of the property instead of the parent object

### 0.18.0
###### Features
- New rule [E3032](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3032) to check the size of lists
- New rule [E3502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3502) to check JSON Object Size using definitions in the spec file
- New rule [E3033](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3033) to test the minimum and maximum length of a string
- New rule [E3034](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3034) to validate the min and max of a number
- Remove Ebs Iops check from [E2504](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2504) and use rule [E3034](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3034) instead
- Remove rule [E2509](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2509) and use rule [E3033](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3033) instead
- Remove rule [E2508](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2508) as it replaced by [E3032](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3032) and [E3502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3502)
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to check that there are at least two 2 Subnets or SubnetMappings for ALBs
- SAM requirement upped to minimal version of 1.10.0
###### CloudFormation Specifications
- Extend specs to include:
  - `ListMin` and `ListMax` for the minimum and maximum size of a list
  - `JsonMax` to check the max size of a JSON Object
  - `StringMin` and `StringMax` to check the minimum and maximum length of a String
  - `NumberMin` and `NumberMax` to check the minimum and maximum value of a Number, Float, Long
- Update State and ExecutionRoleArn to be required on AWS::DLM::LifecyclePolicy
- Add AllowedValues for PerformanceInsightsRetentionPeriod for AWS::RDS::Instance
- Add AllowedValues for the AWS::GuardDuty Resources
- Add AllowedValues for AWS::EC2 VPC and VPN Resources
- Switch IAM Instance Profiles for certain resources to the type that only takes the name
- Add regex pattern for IAM Instance Profile when a name (not Arn) is used
- Add regex pattern for IAM Paths
- Add Regex pattern for IAM Role Arn
- Update OnlyOne spec to require require at least one of Subnets or SubnetMappings with ELB v2
###### Fixes
- Fix serverless transform to use DefinitionBody when Auth is in the API definition
- Fix rule [W2030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2030) to not error when checking SSM or List Parameters

### 0.17.1
###### Features
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to make sure NLBs don't have a Security Group configured
###### CloudFormation Specifications
- Add all the allowed values of the `AWS::Glue` Resources
- Update OnlyOne check for `AWS::CloudWatch::Alarm` to only `MetricName` or `Metrics`
- Update Exclusive check for `AWS::CloudWatch::Alarm` for properties mixed with `Metrics` and `Statistic`
- Update CloudFormation specs to 2.29.0
- Fix type with MariaDB in the AllowedValues
- Update pricing information for data available on 2018.3.29
###### Fixes
- Fix rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to not look for a sub is needed when looking for iot strings in policies
- Fix rule [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) to allow for ActionId Versions of length 1-9 and meets regex `[0-9A-Za-z_-]+`
- Fix rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to allow for `Parameters` inside a `Pass` action
- Fix an issue when getting the location of an error in which numbers are causing an attribute error

### 0.17.0
###### Features
- Add new rule [E3026](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3026) to validate Redis cluster settings including AutomaticFailoverEnabled and NumCacheClusters.  Status: Released
- Add new rule [W3037](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3037) to validate IAM resource policies.  Status: Experimental
- Add new parameter `-e/--include-experimental` to allow for new rules in that aren't ready to be fully released
###### CloudFormation Specifications
- Update Spec files to 2.28.0
- Add all the allowed values of the AWS::Redshift::* Resources
- Add all the allowed values of the AWS::Neptune::* Resources
- Patch spec to make AWS::CloudFront::Distribution.LambdaFunctionAssociation.LambdaFunctionARN required
- Patch spec to make AWS::DynamoDB::Table AttributeDefinitions required
###### Fixes
- Remove extra blank lines when there is no errors in the output
- Add exception to rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to have exceptions for EMR CloudWatchAlarmDefinition
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to allow for literals in a Sub
- Remove sub checks from rule [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) as it won't match in all cases of an allowed pattern regex check
- Correct typos for errors in rule [W1001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1001)
- Switch from parsing a template as Yaml to Json when finding an escape character
- Fix an issue with SAM related to transforming templates with Serverless Application and Lambda Layers
- Fix an issue with rule [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) when non strings were used for Stage Names

### 0.16.0
###### Features
- Add rule [E3031](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3031) to look for regex patterns based on the patched spec file
- Remove regex checks from rule [E2509](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2509)
- Add parameter `ignore-templates` to allow the ignoring of templates when doing bulk linting
###### CloudFormation Specifications
- Update Spec files to 2.26.0
- Add all the allowed values of the AWS::DirectoryService::* Resources
- Add all the allowed values of the AWS::DynamoDB::* Resources
- Added AWS::Route53Resolver resources to the Spec Patches of ap-southeast-2
- Patch the spec file with regex patterns
- Add all the allowed values of the AWS::DocDb::* Resources
###### Fixes
- Update rule [E2504](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2504) to have '20000' as the max value
- Update rule [E1016](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1016) to not allow ImportValue inside of Conditions
- Update rule [E2508](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2508) to check conditions when providing limit checks on managed policies
- Convert unicode to strings when in Py 3.4/3.5 and updating specs
- Convert from `awslabs` to `aws-cloudformation` organization
- Remove suppression of logging that was removed from samtranslator >1.7.0 and incompatibility with
samtranslator 1.10.0

### 0.15.0
###### Features
- Add scaffolding for arbitrary Match attributes, adding attributes for Type checks
- Add rule [E3024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3024) to validate that ProvisionedThroughput is not specified with BillingMode PAY_PER_REQUEST
###### CloudFormation Specifications
- Update Spec files to 2.24.0
- Update OnlyOne spec to have BlockDeviceMapping to include NoDevice with Ebs and VirtualName
- Add all the allowed values of the AWS::CloudFront::* Resources
- Add all the allowed values of the AWS::DAX::* Resources
###### Fixes
- Update config parsing to use the builtin Yaml decoder
- Add condition support for Inclusive [E2521](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2521), Exclusive [E2520](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2520), and AtLeastOne [E2522](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2522) rules
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to better check Resource strings inside IAM Policies
- Improve the line/column information of a Match with array support

### 0.14.1
###### CloudFormation Specifications
- Update CloudFormation Specs to version 2.23.0
- Add allowed values for AWS::Config::* resources
- Add allowed values for AWS::ServiceDiscovery::* resources
- Fix allowed values for Apache MQ
###### Fixes
- Update rule [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) to not error when using a list from a custom resource
- Support simple types in the CloudFormation spec
- Add tests for the formatters

### 0.14.0
###### Features
- Add rule [E3035](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3035) to check the values of DeletionPolicy
- Add rule [E3036](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3036) to check the values of UpdateReplacePolicy
- Add rule [E2014](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2014) to check that there are no REFs in the Parameter section
- Update rule [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to support TLS on NLBs
###### CloudFormation Specifications
- Update CloudFormation spec to version 2.22.0
- Add allowed values for AWS::Cognito::* resources
###### Fixes
- Update rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to allow GetAtts to Custom Resources under a Condition

### 0.13.2
###### Features
- Introducing the cfn-lint logo!
- Update SAM dependency version
###### Fixes
- Fix CloudWatchAlarmComparisonOperator allowed values.
- Fix typo resoruce_type_spec in several files
- Better support for nested And, Or, and Not when processing Conditions

### 0.13.1
###### CloudFormation Specifications
- Add allowed values for AWS::CloudTrail::Trail resources
- Patch spec to have AWS::CodePipeline::CustomActionType Version included
###### Fixes
- Fix conditions logic to use AllowedValues when REFing a Parameter that has AllowedValues specified

### 0.13.0
###### Features
- New rule [W1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1011) to check if a FindInMap is using the correct map name and keys
- New rule [W1001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1001) to check if a Ref/GetAtt to a resource that exists when Conditions are used
- Removed logic in [E1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1011) and moved it to [W1011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1011) for validating keys
- Add property relationships for AWS::ApplicationAutoScaling::ScalingPolicy into Inclusive, Exclusive, and AtLeastOne
- Update rule [E2505](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2505) to check the netmask bit
- Include the ability to update the CloudFormation Specs using the Pricing API
###### CloudFormation Specifications
- Update to version 2.21.0
- Add allowed values for AWS::Budgets::Budget
- Add allowed values for AWS::CertificateManager resources
- Add allowed values for AWS::CodePipeline resources
- Add allowed values for AWS::CodeCommit resources
- Add allowed values for EC2 InstanceTypes from pricing API
- Add allowed values for RedShift InstanceTypes from pricing API
- Add allowed values for MQ InstanceTypes from pricing API
- Add allowed values for RDS InstanceTypes from pricing API
###### Fixes
- Fixed README indentation issue with .pre-commit-config.yaml
- Fixed rule [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) to allow for multiple inputs/outputs in a CodeBuild task
- Fixed rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to allow for a period or no period at the end of a ACM registration record
- Update rule [E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001) to support UpdateReplacePolicy
- Fix a cli issue where `--template` wouldn't be used when a .cfnlintrc was in the same folder
- Update rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) and [E1024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3002) to support packaging of AWS::Lambda::LayerVersion content

### 0.12.1
###### CloudFormation Specifications
- Add AWS::WorkSpaces::Workspace.WorkspaceProperties ComputeTypeName, RunningMode allowed values
- Fix AWS::CloudWatch::Alarm to point Metrics at AWS::CloudWatch::Alarm.MetricDataQuery
###### Fixes
- Update rule [E1024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1024) to support Fn::Sub inside Fn::Cidr

### 0.12.0
###### Features
- Update rule [E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019) to not allow for lists directly when doing a Ref or GetAtt to a list
- Move parameter checks from rule [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3030) to a new rule [W2030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2030)
###### CloudFormation Specifications
- Updated to version 2.19.0
- Add S3 Bucket Allowed Values
- Add Route53 Allowed Values
- Add CodeDeploy Allowed Values
- Add AWS::SecretsManager::SecretTargetAttachment TargetType Allowed Values
- Add AWS::SES::ReceiptRule.Rule TlsPolicy Allowed Values
- Add AWS::AutoScaling::AutoScalingGroup, AWS::Route53::RecordSetGroup, and AWS::AutoScaling::AutoScalingGroup to OnlyOne
###### Fixes
- Improve [W7001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W7001) error message

### 0.11.1
###### CloudFormation Specifications
- Support Ref to IAM::Role or IAM::InstanceProfile with values looking for an ARN
- AWS::Batch::ComputeEnvironment InstanceRole is an InstanceProfile not Role
###### Fixes
- Add debug options to print a stack trace for rule E0002
- Update rule [E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015) to include a try/catch around AllowedPattern testing to catch errors caused by non Python supported regex

### 0.11.0
###### Features
- Add rule [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3030) to use the newly patched spec to check resource properties values.  Update the following rules replaced by [E3030](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3030).
  - Delete rule [W2512](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2512)
  - Delete rule [E2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2531)
  - Move allowed values check in rule [E2505](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2505)
- Add rule [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008) to use the newly patched spec to check a resource properties Ref and GetAtt.  Update the following rules replaced by [E3008](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3008).
  - Delete rule [E2502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2502)
  - Delete rule [W2505](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2505)
- Improve rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to check MX records
###### CloudFormation Specifications
- Update CloudFormation specs to 2.18.1
- Append the CloudFormation spec to include:
  - AllowedValues for resource properties
  - Allowed Ref/GetAtts for resource properties
- Add specs for regions `eu-north-1`, `us-gov-east-1`, `us-gov-west-1`
- Add `AWS::StepFunctions::StateMachine` in all supported regions
- Add `AWS::CloudWatch::Alarm.Metric`, `AWS::CloudWatch::Alarm.MetricDataQuery` and `AWS::CloudWatch::Alarm.MetricStat` in all supported regions
- Add `AWS::Lambda::LayerVersion`, `AWS::Lambda::LayerVersion.Content`, and `AWS::Lambda::LayerVersionPermission` in all supported regions
###### Fixes
- Fix description on rule [W2501](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2501) to be more informative
- Update rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to allow `Parameters` in a `Task` in a Step Function
- Fix rule [E1010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1010) to allow Refs in the GetAtt attribute section
- Add `AWS::CloudFormation::Init` as an exception for rule E1029
- Add `Informational` error messages to JSON outputs
- Fix file searching `**/*` to recursively search in Python 3.5 and greater
- Update CopyRight from 2018 to 2019

### 0.10.2
###### Features
- Code coverage testing integrated into the CI process
- Update CloudFormation specs to 2.18.0
###### Fixes
- Fix rule [E2505](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2505) to allow for SSM parameters when checking Cidr and Tenancy parameters
- Fix rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to not error on API Gateway stageVariables

### 0.10.1
###### Features
- Support stdin for reading and testing templates
###### Fixes
- Remove dependency on regex package as it requires gcc
- Remove rule [E3507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3507) because it depends on regex package

### 0.10.0
###### Features
- Update specs to version 2.16.0
###### Fixes
- Require pathlib2 in Python versions earlier than 3.4.0
- Update aws-sam-translator to v1.8.0
- Update requests dependency to be at least version 2.15.0
- Add Python 3.7 support for Lambda
- Provide valid Python runtimes in rule [E2531](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2531) error message
- Allow Fn::Sub inside a Fn::Sub for rule [E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019)
- Add hardcoded list check as invalid in rule [E6003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6003)
- Fix home expansion with when looking for .cfnlintrc in Python 3.4
- Add testing in Travis for Py34, Py35, Py37
- Prevent spaces after the comma in spec file
- Update allowed Lambda Runtimes to include provided and ruby

### 0.9.2
###### Features
- Update specs to version 2.15.0
###### Fixes
- Fix rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to allow multiple text records of up to 255 characters
- Fix rule [E3016](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3016) to handle conditions in Update Policies
- Fix rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to not fail when using a Fn::Sub and a number for a param

### 0.9.1
###### Features
- Add support for eu-west-3 and ap-northeast-3
- Add Resource Type AWS::CloudFormation::Macro to CloudFormation Spec
###### Fixes
- Fix the error message for YAML null being off by 1 line and 1 column number
- Add Custom Error for when trying to access an attribute in the classes that make up the template
- Fix an issue with deepcopy not creating copies with start and end marks
- Fix 4 rules that would fail when trying to create the path of the error and running into an integer
- Fix rule [E2015](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2015) to force parameter default values to be a string when testing against the AllowedPattern regex pattern
- Fix a bug in the config engine in which append rules would have gone to override spec
- Remove exit calls from functions that are used in integrations preventing pre-mature failures
- Fix rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) [E3003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3003) to support functions that may be able to support objects

### 0.9.0
###### Features
- Add rule [E8002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E8002) to validate if resource Conditions or Fn::If conditions are defined
- Improve rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to validate custom resources when custom specs are addended to the resource spec using override-spec
- Allow for configuration of cfn-lint using configuration files in the project and home folder called .cfnlintrc
- Updated specs to versions release 2.12.0
###### Fixes
- Fix rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to not fail when looking for lists of objects and using a FindInMap or GetAtt to a custom resource as both could suppliy a list of objects
- Remove rule [E1025](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1025) which was duplicative to the more extensive rule E8002
- Fix rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to allow for quotes when checking the length
- Add generic exception handling to SAM transforming functions
- Complete redo how we handle arguments to fix issues created when linting multiple files with cfn-lint configurations in the file
- New CloudFormation spec patch to not require CidrBlock on resource type AWS::EC2::NetworkAclEntry
- New updates to AtLeastOne.json definition to require CidrBlock or Ipv6CidrBlock on resource type AWS::EC2::NetworkAclEntry
- A few documentation improvements

### 0.8.3
###### Features
- Add rule [E3022](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3022) to validate that there is only one SubnetRouteTableAssociation per subnet
###### Fixes
- Fix rule [E2502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2502) to check Arn and Name for AWS::EC2::LaunchTemplate resources
- Fix rule [E3016](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3016) to remove use of Path which may not be defined in certain scenarios
- Fix base rule Class so that resource_property_types and resource_sub_property_types is initialized from on every new rule and not copied from previous rules that were initialized
- Fix conversions of transformed templates in which keys stayed as str(s) instead of str_node(s)

### 0.8.2
###### Fixes
- Update rule [E2502](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2502) to allow GetAtt against a nested stack or custom resource
- Update rules [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) and [E2540](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2540) to support conditions inside the CodePipeline
- Fix types in rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to now include InputPath and OutputPath
- Update rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to skip missing sub when looking at parameters in IAM policies
- Update rule [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) to allow for strings in the IAM policy
- Update rule [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) to allow the policy statement to be an object along with a list

### 0.8.1
###### Features
- Update Specs to the versions released October 19th, 2018
###### Fixes
- Fix rule [E2541](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2541) to not fail on non-string values

### 0.8.0
###### Features
- Created a process to patch the CloudFormation Spec and patched a bunch of issues
- Support pre-commit hooks for linting templates
- Add rule [E3021](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3021) to that 5 or less targets are added to a CloudWatch Event
- Add rule [E1029](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1029) to look for Sub variables that aren't inside a Sub
- Add rule [I3011](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#I3011) to validate that DynamDB Tables have deletion policy specified as the default is to delete the database.
- Add support for `info` errors
###### Fixes
- Update search_deep_keys to look for items in the Global section which is lost in a Transformation
- Clean up failures when loading files that are not yaml or json

### 0.7.4
###### Features
- Support parsing multiple files from the command line
- New rule [E3016](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3016) to validate a resources UpdatePolicy configuration
###### Fixes
- Removes sub parameter check from rule [E1012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1012). The same check is covered by
[E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019)
- Fix rule [E1010](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1010) when using a string not an array with Fn::Sub
- Fix rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) ignore intrinsic functions when checking values

### 0.7.3
###### Features
- Update the custom objects for the template to directly allow the calling of getting items and checking items that is condition safe
- Update CloudFormation Specs to 2018-09-21 released specs
###### Fixes
- Fix rule [E2540](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2540) to not fail when the stage names aren't strings
- Fix rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to not fail when processing Ref AWS::NoValue
- Core functionality updated to fail when extending rules directory doesn't exist
- Fix rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) metadata isn't supported as a resource property
- Fix rule [E2509](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2509) to not error when using a function for description

### 0.7.2
###### Fixes
- Fix rule [W2501](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2501) to support dashes in KMS Key name
- Fix rule [E2543](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2543) to not fail when the type of a step isn't known
- Fix rule [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) to have an exception for ECR Policies.  Resource isn't required.
- Several Python cleanup items around initializing lists, how version is loaded, and dropping 'discover' in testing

### 0.7.1
###### Fixes
- Fix core decoding so the true error of a template parsing issue is visible to the user

### 0.7.0
###### Features
- New Rule [W1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1019) to make sure any Sub variables are used in the string
- New Rule [E2532](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2532) to start basic validation of state machine syntax
- New Rule [W1020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W1020) to see if Sub is needed and variables are being used
- New Rule [E1028](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1028) validate that first element in a Fn::If array is a string
- New Rule [W3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3002) to warn when templated templates are used
- Update Rule [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) to check resource base policies
- Add Rule [W2511](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2511) to warn when using an older version of IAM Policy Version
###### Fixes
- Update Rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to allow for templated code
- Update Rule [E1024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1024) to allow Cidr function to use GetAtt
- Fix core functionality to not error if the template is an array or string instead of an object

### 0.6.1
###### Fixes
- Fixes an issue where Template.get_values would return `Ref: AWS::NoValue`. This will no longer be returned as it is considered to be a Null value.

### 0.6.0
###### Features
- Update formatters to be similar from JSON and text outputs and modularize for easier growth later
- Don't raise an error with [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) when doing ACM DNS validation registration
- Add rule [E7003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E7003) to validate that mapping keys are strings.
- Add rule [E1027](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1027) to validate that dynamic reference secure strings are to supported properties
- Add rule [E1004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1004) to validate that the Template Description is only a string
- Add rule [E6005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6005) to validate that an Output Description is only a string
- Add rule [E6012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E6012) to validate that an Output Description is less than the maximum length
###### Fixes
- Fix core libraries to handle conditions around resource properties so that the resource and property checks still run
- Fix core libraries to handle the special property type `Tag` so that its checked when a rule is doing a Property Check

### 0.5.2
###### Fixes
- Support additional attributes in spec file for [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3003)
- Check custom resources as if they are 'AWS::CloudFormation::CustomResource' in rule [E3003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3003)
- Fix [W6001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W6001) when an ImportValue is used to another function
- Fix [W2501](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W2501) to support the new dynamic reference feature

### 0.5.1
###### Features
- Update rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to support CAA and CNAME record checks
- Update specs to ones released on August 16, 2018

### 0.5.0
###### Features
- Load all instances of CloudFormationLintRule in a file. Class doesn't need to match the filename anymore
- Allow load yaml to accept a string allowing people to use cfn-lint as a module
- Add rule [W6001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W6001) to test outputs that are just using an import value
- Update specs to ones released on August 10, 2018
###### Fixes
- Update [E2507](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2507) to support conditions and using get_values to test all condition paths
- Update [E2521](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2521), [E2523](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2523) to support conditions and using get_values to test all condition paths
- Rewrite [E2503](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2503) to support intrinsic functions and conditions and lower case protocols
- Fix [E1018](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1018) to support Sub inside a Split function
- Fix [E3003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3003) description messages to be more informative
- Fix [E3001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3001) to not require parameters when CreationPolicy is used
- Fix SAM region when no region is available from a local AWS profile or environment variable.

### 0.4.2
###### Features
- Update rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to support AAAA record checks
###### Fixes
- Fix many rules that would fail if a sub parameter had a space at the beginning or end
- Fix crashing issues when trying to get resources that aren't properly configured

### 0.4.1
###### Features
- Update CloudFormation Specs to July 20th, 2018
###### Fixes
- Fix an issue with Exclusive resource properties and RDS with Snapshot and Password

### 0.4.0
###### Features
- Update CloudFormation specs to July 16th, 2018
- Support comma lists for regions, append rules, and ignore check parameters
- Added documentation explaining Resource Specification based rules
###### Fixes
- Fix a bunch of typos across many different rules
- Support DeepCopy with Template and custom String classes used for marking up templates
- Fix Rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) to support CommaDelimitedList when looking for List Parameters
- Fix core engine to check that something is a Dict instead of assuming it is

### 0.3.5
###### Features
- Update CloudFormation Specs to July 12th, 2018
- Rule [E7012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E7012) added to check the limits of attributes in a Mapping
- Rule [E2012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2012) added to check maximum size of a parameter value
- Rule [E1003](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1003) added to check the maximum length of the template Description
- Guide created to help new users write new rules
###### Fixes
- Catch KeyError when trying to discover the line and column number of an error
- Update Lambda rules to support dotnet core
- Fix rule [E1017](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1017) so we unpack first element of select as a dict
- Fix rule [E1024](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1024) to support ImportValue and appropriately checking number for the last element

### 0.3.3
###### Features
- Support for Yaml C Parser when available.
- Catch rule processing errors and raise a lint error in their place.
- Add rules for the limit on Parameter, Mapping, Resource and Output names
- Add Rule [W3005](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W3005) to warn for when DependsOn is specified but not needed
- Add Rule [E2509](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2509) to check if Security Group Descriptions are properly configured
- Add `source_url` to rules so rule reference documentation can be provided
###### Fixes
- Fixed issues when Conditions had lists for values
- Fixed issue where underscore was allowed for AlphaNumeric names

### 0.3.2
###### Features
- Try/Catch added to rule processing so code failures in rules won't crash cfn-lint
- Parse YAML files using C parser when available.  Greatly speeds up YAML parsing.
###### Fixes
- Template class updated to handle conditions where lists are in the true/false values
- Fix regex for checking Resource, Output, etc. names to not include underscore

### 0.3.1
###### Features
- Update rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020) to validate A recordsets
###### Fixes
- Require "aws-sam-translator" dependency be at least 1.6.0
- Add support for wildcards in rule [E3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3013) - Support conditions in Lists for rule [E3002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3002) - Include filename when we run into Null and Duplicate values when parsing yaml
- Rule W2510 now allows for AllowedValues instead of just Min/MaxValue for compliance of Lambda MemorySize
- Rule [E2530](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2530) updated to checked AllowedValues for compliance of Lambda MemorySize

### 0.3.0
###### Features
- Serverless Transforms now handled by SAM libraries
- Add Rule [E2508](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2508): Add checks for IAM
  - Managed Policies attached to IAM user, group or role can't be more than 10
  - An IAM user can be a member of no more than 10 groups
  - There can only be 1 role in an instance profile
  - AssumeRolePolicyDocument size is less than <2048 characters
- Add Rule [E1002](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1002): Check overall template size to make sure its below
- Add Rule [E3013](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3013): CloudFront aliases should contain valid domain names
- Add Rule [E3020](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3020): Check if all RecordSets are correctly configured
  - Strings end and start with double quotes
  - Size is less than 256 characters
  - Record Types are within the specification
- Short hand parameter switches and no longer need --template
###### Fixes
- Don't report a Condition not being used if it is used by another Condition

### 0.2.2
###### Fixes
- Fixed issues with Yaml and Json parsing for complex strings in Python 2.7
- Added eu-central-1 Availability Zones to acceptable AZ list
- Added nodejs8.10 to supported Lambda
- Added Version as an attribute for a Custom Resource
- Parseable output is now colon(:) delimited

### 0.2.1
###### Features
- Added AllowedValues for Cidr parameter checking Rule W2509
- Add Rule [E2004](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E2004) to check Allowed values for Cidr parameters are a valid Cidr range
- Disable mapping Name checks [W7001](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#W7001) if dynamic mapping names are used (Ref, FindInMap)
- New Rule [E1026](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1026) to make sure Ref's in 'Conditions' are to parameters and not resources
- Updated CloudFormation specs to June 5th, 2018
###### Fixes
- Fixed an issue with Rule [E1019](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E1019) not giving errors when there was a bad pseudo parameter
- Fixed an issue where conditions with Refs were validated as strings instead of Refs
- Fix crash errors when an empty yaml file is provided
- Updated condition functions to return the full object (Ref isn't translated while looking for AWS::NoValue)
- Support Map Type properties when doing PrimitiveType check [E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3012) - Fix an issue when boolean values not being checked when using check_value

### 0.2.0
###### Features
- Standard cfn-lint Errors ([E0000](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E0000)) for null, duplicate, and parse errors
- Add a new check for CloudFormation limits
- Add a new check for Parameter, Resource, Output, and Mapping names
- Update specs to those released on May 25th, 2018
- Strong type checking for property values result in Errors ([E3012](https://github.com/aws-cloudformation/cfn-python-lint/blob/main/docs/rules.md#E3012))
###### Fixes
- Transform logic updated to not add a Role if one is specified for a serverless function
- Fixed logic around Fn::If when the result is an object
- Fix conditions when checking property value structure

### 0.1.0
###### Features
- Update CloudFormation specs to include recent releases
- Add checks for duplicate resource names
- Add checks for null values in templates
- Add support in Circular Dependency checks to go multiple levels deep
- Add check for unused mappings
- Add check for unused and not found conditions
- Convert Errors to Warnings that don't cause a failure when implementing a template
###### Fixes
- Fix check for cfn-lint configurations in templates
- Fix Sub Functions checks failing on sub stacks or custom resources
- Fix Serverless Transforms not failing when trying to create multiple RestApiIds
- Fix TOX encoding issues with certain JSON files
- Update Lambda Memory size to 3008
- Fix FindInMap failing when the first parameter is also FindInMap
- Fix key search function to appropriately respond to nested finds (FindInMap inside a FindInMap)

### 0.0.10
###### Features
- Capability to merge and modify the CloudFormation spec with provided JSON
  - Allows for changing what properties are required
  - Can change what resource types are allowed
- Remove warnings that were in error checks to keep errors focused on issues preventing success
- Improve circular dependency checks to go multiple levels deep
- Check null and duplicate values in JSON and YAML templates
###### Fixes
- Some primitive type properties were not getting checked
- Include support for Long as a number based check
- Improve get condition values to support more complex scenarios

### 0.0.8
###### Features
- Added a rule to check for only one resource property in a set
- Added a rule for more than one of resource properties in a set
- Added a rule for mutually exclusive resource properties

###### Fixes
- Support parsing JSON files that have tabs
- Better error handling for when a property is a list instead of an object
- Error handling for when files can't be read or don't exist

### 0.0.7
###### Features
- Fix for supporting more parameter types when checking REFs to parameters for Security Groups

### 0.0.6
###### Features
- Exit code non zero on errors or warnings

### 0.0.5
###### Features
- Testing CloudFormation resources against the Resource Spec
- Test Functions against supported included functions
- Test overall CloudFormation structure
- Test Regionalization of a template against the Resource Spec
- Ability to add additional rules on parameter
- In depth checks of values around AWS::EC2::VPC, AWS::EC2::Subnet, and AWS::EC2::SecurityGroup
