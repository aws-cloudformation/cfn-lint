"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.api import lint
from cfnlint.jsonschema import ValidationError
from cfnlint.rules.functions.GetAtt import GetAtt
from cfnlint.rules.functions.GetAttFormat import GetAttFormat
from cfnlint.rules.jsonschema.CfnLintKeyword import CfnLintKeyword


@pytest.fixture(scope="module")
def rule():
    rule = GetAtt()
    yield rule


_template = {
    "Resources": {
        "MyBucket": {"Type": "AWS::S3::Bucket"},
        "MyCodePipeline": {"Type": "AWS::CodePipeline::Pipeline"},
        "DocDBCluster": {"Type": "AWS::DocDB::DBCluster"},
        "MyServerlessApplication": {"Type": "AWS::Serverless::Application"},
    },
    "Parameters": {
        "MyResourceParameter": {"Type": "String", "Default": "MyBucket"},
        "MyAttributeParameter": {"Type": "String", "AllowedValues": ["Arn"]},
    },
}

_sam_webfunction_template = {
    "Transform": "AWS::Serverless-2016-10-31",
    "Resources": {
        "WebApp": {
            "Type": "AWS::Serverless::WebFunction",
            "Properties": {
                "Runtime": "nodejs24.x",
                "CodeUri": "s3://my-bucket/code.zip",
                "AuthType": "ApplicationManaged",
            },
        },
    },
}

_sam_graphqlapi_template = {
    "Transform": "AWS::Serverless-2016-10-31",
    "Resources": {
        "GraphQLApi": {
            "Type": "AWS::Serverless::GraphQLApi",
            "Properties": {
                "SchemaInline": "type Query { hello: String }",
                "Auth": {"Type": "AWS_IAM"},
            },
        },
    },
}


_template_with_transform = _template.copy()
_template_with_transform["Transform"] = "AWS::LanguageExtensions"

_custom_template = {
    "Resources": {
        "MyCustomResource": {
            "Type": "Custom::Thing",
            "Properties": {"ServiceToken": "arn:aws:lambda:us-east-1:1:function:f"},
        },
    },
}


class _Pass(CfnLintKeyword):
    id = "AAAAA"

    def __init__(self) -> None:
        super().__init__(keywords=["*"])

    def validate(self, validator, s, instance, schema):
        return
        yield


class _Fail(CfnLintKeyword):
    id = "BBBBB"

    def __init__(self) -> None:
        super().__init__(keywords=["*"])

    def validate(self, validator, s, instance, schema):
        yield ValidationError("Fail")


@pytest.mark.parametrize(
    "name,instance,schema,template,child_rules,expected",
    [
        (
            "Valid GetAtt with a good attribute",
            {"Fn::GetAtt": ["MyBucket", "Arn"]},
            {"type": "string"},
            _template,
            {},
            [],
        ),
        (
            "Valid GetAtt on a SAM WebFunction resolves against the "
            "generated Lambda WebFunction",
            {"Fn::GetAtt": ["WebApp", "FunctionArn"]},
            {"type": "string"},
            _sam_webfunction_template,
            {},
            [],
        ),
        (
            "Valid GetAtt on a SAM WebFunction for State",
            {"Fn::GetAtt": ["WebApp", "State"]},
            {"type": "string"},
            _sam_webfunction_template,
            {},
            [],
        ),
        (
            "Invalid GetAtt on a SAM WebFunction rejects attributes "
            "outside the generated resource",
            {"Fn::GetAtt": ["WebApp", "Arn"]},
            {"type": "string"},
            _sam_webfunction_template,
            {},
            [
                ValidationError(
                    "'Arn' is not one of ['FunctionArn', 'State', "
                    "'StateReason', 'CreatedAt', 'UpdatedAt'] "
                    "in ['us-east-1']",
                    path=deque(["Fn::GetAtt", 1]),
                    schema_path=deque([]),
                    validator="fn_getatt",
                ),
            ],
        ),
        (
            "Valid GetAtt on a SAM GraphQLApi resolves against the "
            "generated AppSync GraphQLApi",
            {"Fn::GetAtt": ["GraphQLApi", "ApiId"]},
            {"type": "string"},
            _sam_graphqlapi_template,
            {},
            [],
        ),
        (
            "Invalid GetAtt on a SAM GraphQLApi rejects attributes "
            "outside the generated resource",
            {"Fn::GetAtt": ["GraphQLApi", "Id"]},
            {"type": "string"},
            _sam_graphqlapi_template,
            {},
            [
                ValidationError(
                    "'Id' is not one of ['ApiId', 'Arn', "
                    "'GraphQLEndpointArn', 'GraphQLDns', 'GraphQLUrl', "
                    "'RealtimeDns', 'RealtimeUrl'] in ['us-east-1']",
                    path=deque(["Fn::GetAtt", 1]),
                    schema_path=deque([]),
                    validator="fn_getatt",
                ),
            ],
        ),
        (
            "Invalid GetAtt with bad attribute",
            {"Fn::GetAtt": ["MyBucket", "foo"]},
            {"type": "string"},
            _template,
            {},
            [
                ValidationError(
                    "'foo' is not one of ['Arn', 'DomainName',"
                    " 'DualStackDomainName', 'RegionalDomainName',"
                    " 'MetadataTableConfiguration.S3TablesDestination.TableNamespace',"
                    " 'MetadataTableConfiguration.S3TablesDestination.TableArn',"
                    " 'MetadataConfiguration.Destination',"
                    " 'MetadataConfiguration.JournalTableConfiguration.TableName',"
                    " 'MetadataConfiguration.JournalTableConfiguration.TableArn',"
                    " 'MetadataConfiguration.InventoryTableConfiguration.TableName',"
                    " 'MetadataConfiguration.InventoryTableConfiguration.TableArn',"
                    " 'MetadataConfiguration.AnnotationTableConfiguration.TableName',"
                    " 'MetadataConfiguration.AnnotationTableConfiguration.TableArn',"
                    " 'WebsiteURL'] "
                    "in ['us-east-1']",
                    path=deque(["Fn::GetAtt", 1]),
                    schema_path=deque([]),
                    validator="fn_getatt",
                ),
            ],
        ),
        (
            "Invalid GetAtt with bad resource name",
            {"Fn::GetAtt": ["Foo", "bar"]},
            {"type": "string"},
            _template,
            {},
            [
                ValidationError(
                    "'Foo' is not one of ['MyBucket', "
                    "'MyCodePipeline', 'DocDBCluster', "
                    "'MyServerlessApplication']",
                    path=deque(["Fn::GetAtt", 0]),
                    schema_path=deque(["enum"]),
                    validator="fn_getatt",
                ),
            ],
        ),
        (
            "Invalid GetAtt with a bad type",
            {"Fn::GetAtt": {"foo": "bar"}},
            {"type": "string"},
            _template,
            {},
            [
                ValidationError(
                    "{'foo': 'bar'} is not of type 'string', 'array'",
                    path=deque(["Fn::GetAtt"]),
                    schema_path=deque(["cfnContext", "schema", "type"]),
                    validator="fn_getatt",
                ),
            ],
        ),
        (
            "Invalid GetAtt string form without an attribute",
            {"Fn::GetAtt": "MyBucket"},
            {"type": "string"},
            _template,
            {},
            [
                ValidationError(
                    "{'Fn::GetAtt': 'MyBucket'} is not a valid GetAtt. "
                    "It must specify a resource and an attribute name",
                    path=deque(["Fn::GetAtt"]),
                    validator="fn_getatt",
                ),
            ],
        ),
        (
            "Valid GetAtt to a custom resource attribute with non-alphanumerics",
            {"Fn::GetAtt": "MyCustomResource.My_Attribute-1"},
            {"type": "string"},
            _custom_template,
            {},
            [],
        ),
        (
            "Invalid GetAtt with a bad response type",
            {"Fn::GetAtt": "MyBucket.Arn"},
            {"type": "array"},
            _template,
            {},
            [
                ValidationError(
                    "{'Fn::GetAtt': 'MyBucket.Arn'} is not of type 'array'",
                    path=deque(["Fn::GetAtt"]),
                    schema_path=deque(["type"]),
                    validator="fn_getatt",
                ),
            ],
        ),
        (
            "Invalid GetAtt with a bad response type and multiple types",
            {"Fn::GetAtt": "MyBucket.Arn"},
            {"type": ["array", "object"]},
            _template,
            {},
            [
                ValidationError(
                    "{'Fn::GetAtt': 'MyBucket.Arn'} is not of type 'array', 'object'",
                    path=deque(["Fn::GetAtt"]),
                    schema_path=deque(["type"]),
                    validator="fn_getatt",
                ),
            ],
        ),
        (
            "Valid GetAtt with integer to string",
            {"Fn::GetAtt": "MyCodePipeline.Version"},
            {"type": ["integer"]},
            _template,
            {},
            [],
        ),
        (
            "Valid GetAtt with exception type",
            {"Fn::GetAtt": "DocDBCluster.Port"},
            {"type": ["string"]},
            _template,
            {},
            [],
        ),
        # (
        #    "Invalid GetAtt with integer to string",
        #    {"Fn::GetAtt": "MyCodePipeline.Version"},
        #    {"type": ["integer"]},
        #    {
        #        "strict_types": True,
        #    },
        #    {},
        #    [
        #        ValidationError(
        #            (
        #                "{'Fn::GetAtt': 'MyCodePipeline.Version'} "
        #                "is not of type 'integer'"
        #            ),
        #            path=deque(["Fn::GetAtt"]),
        #            schema_path=deque(["type"]),
        #            validator="fn_getatt",
        #        )
        #    ],
        # ),
        (
            "Valid GetAtt with one good response type",
            {"Fn::GetAtt": "MyBucket.Arn"},
            {"type": ["array", "string"]},
            _template,
            {},
            [],
        ),
        (
            "Valid GetAtt to a serverless application output",
            {"Fn::GetAtt": "MyServerlessApplication.Outputs.TopicArn"},
            {"type": "string"},
            _template,
            {},
            [],
        ),
        (
            "Valid Ref in GetAtt for resource",
            {"Fn::GetAtt": [{"Ref": "MyResourceParameter"}, "Arn"]},
            {"type": "string"},
            _template_with_transform,
            {},
            [],
        ),
        (
            "Valid Ref in GetAtt for attribute",
            {"Fn::GetAtt": ["MyBucket", {"Fn::Sub": "${MyAttributeParameter}"}]},
            {"type": "string"},
            _template_with_transform,
            {},
            [],
        ),
        (
            "Invalid Ref in GetAtt for attribute",
            {"Fn::GetAtt": ["MyBucket", {"Ref": "MyResourceParameter"}]},
            {"type": "string"},
            _template_with_transform,
            {},
            [
                ValidationError(
                    "'MyBucket' is not one of ['Arn', 'DomainName',"
                    " 'DualStackDomainName', 'RegionalDomainName',"
                    " 'MetadataTableConfiguration.S3TablesDestination.TableNamespace',"
                    " 'MetadataTableConfiguration.S3TablesDestination.TableArn',"
                    " 'MetadataConfiguration.Destination',"
                    " 'MetadataConfiguration.JournalTableConfiguration.TableName',"
                    " 'MetadataConfiguration.JournalTableConfiguration.TableArn',"
                    " 'MetadataConfiguration.InventoryTableConfiguration.TableName',"
                    " 'MetadataConfiguration.InventoryTableConfiguration.TableArn',"
                    " 'MetadataConfiguration.AnnotationTableConfiguration.TableName',"
                    " 'MetadataConfiguration.AnnotationTableConfiguration.TableArn',"
                    " 'WebsiteURL'] in ['us-east-1'] when "
                    "{'Ref': 'MyResourceParameter'} is resolved",
                    path=deque(["Fn::GetAtt", 1]),
                    validator="fn_getatt",
                )
            ],
        ),
        (
            "Invalid Ref in GetAtt for attribute",
            {"Fn::GetAtt": [{"Ref": "MyAttributeParameter"}, "Arn"]},
            {"type": "string"},
            _template_with_transform,
            {},
            [
                ValidationError(
                    "'Arn' is not one of ['MyBucket', "
                    "'MyCodePipeline', 'DocDBCluster', "
                    "'MyServerlessApplication'] when "
                    "{'Ref': 'MyAttributeParameter'} is resolved",
                    path=deque(["Fn::GetAtt", 0]),
                    schema_path=deque(["enum"]),
                    validator="fn_getatt",
                )
            ],
        ),
        (
            "Valid GetAtt with child rules",
            {"Fn::GetAtt": ["MyBucket", "Arn"]},
            {"type": "string"},
            _template,
            {
                "AAAAA": _Pass(),
                "BBBBB": _Fail(),
                "CCCCC": None,
            },
            [ValidationError("Fail")],
        ),
    ],
    indirect=["template"],
)
def test_validate(name, instance, schema, child_rules, expected, validator, rule):
    rule.child_rules = child_rules
    errs = list(rule.fn_getatt(validator, schema, instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"


_unknown = ValidationError(
    "Cannot resolve Fn::GetAtt in composite validation", unknown=True
)
_wrong_attribute = ValidationError(
    "'Foo' is not one of ['Version', 'Arn'] in ['us-east-1']",
    path=deque(["Fn::GetAtt", 1]),
    validator="fn_getatt",
)


@pytest.mark.parametrize(
    "name,instance,own_schema,expected",
    [
        (
            "Wrong attribute",
            {"Fn::GetAtt": ["MyCodePipeline", "Foo"]},
            False,
            [_wrong_attribute],
        ),
        (
            "Wrong attribute in the string form",
            {"Fn::GetAtt": "MyCodePipeline.Foo"},
            False,
            [_wrong_attribute],
        ),
        (
            "Resource that is not in the template",
            {"Fn::GetAtt": ["Foo", "Arn"]},
            False,
            [
                ValidationError(
                    "'Foo' is not one of ['MyBucket', 'MyCodePipeline', "
                    "'DocDBCluster', 'MyServerlessApplication']",
                    path=deque(["Fn::GetAtt", 0]),
                    schema_path=deque(["enum"]),
                    validator="fn_getatt",
                )
            ],
        ),
        (
            "The value of a right attribute stays unknown",
            {"Fn::GetAtt": ["MyCodePipeline", "Arn"]},
            False,
            [_unknown],
        ),
        (
            "An attribute from a function stays unknown",
            {"Fn::GetAtt": ["MyCodePipeline", {"Ref": "MyResourceParameter"}]},
            False,
            [_unknown],
        ),
        (
            "Rules with their own schema leave the names to the resource schema",
            {"Fn::GetAtt": ["MyCodePipeline", "Foo"]},
            True,
            [_unknown],
        ),
    ],
)
@pytest.mark.parametrize("template", [_template], indirect=True)
def test_validate_composite(name, instance, own_schema, expected, validator, rule):
    rule.child_rules = {"E1040": GetAttFormat()}
    validator = validator.evolve(
        context=validator.context.evolve(unresolvable_function_mode=True),
        function_filter=validator.function_filter.evolve(
            validate_dynamic_references=not own_schema
        ),
    )
    errs = list(rule.fn_getatt(validator, {"type": "string"}, instance, {}))
    assert errs == expected, f"Test {name!r} got {errs!r}"


def test_wrong_attribute_in_composite_schema():
    # The SAM schema for Policies is an anyOf, and MaxSize is in the schema of E3706
    matches = lint("""
Transform: AWS::Serverless-2016-10-31
Resources:
  Bucket:
    Type: AWS::S3::Bucket
  Function:
    Type: AWS::Serverless::Function
    Properties:
      Handler: index.handler
      Runtime: python3.14
      CodeUri: s3://my-bucket/code.zip
      Policies:
        - S3ReadPolicy:
            BucketName: !GetAtt Bucket.BucketName
  AutoScalingGroup:
    Type: AWS::AutoScaling::AutoScalingGroup
    Properties:
      AvailabilityZones: !GetAZs ""
      LaunchTemplate:
        LaunchTemplateId: lt-0123456789abcdef0
        Version: "1"
      MinSize: "1"
      MaxSize: !GetAtt Bucket.BucketName
""")
    getatts = [m for m in matches if "BucketName' is not one of" in m.message]
    assert [(m.rule.id, *m.path[1:4], m.path[-3]) for m in getatts] == [
        ("E1010", "Function", "Properties", "Policies", "BucketName"),
        ("E1010", "AutoScalingGroup", "Properties", "MaxSize", "MaxSize"),
    ]
    assert not [m for m in matches if "Exception" in m.message]
    assert "E3706" not in [m.rule.id for m in matches]


_sam_template = {
    "Transform": "AWS::Serverless-2016-10-31",
    "Resources": {
        "Lambda": {
            "Type": "AWS::Serverless::Function",
            "Properties": {"AutoPublishAlias": "live"},
        },
    },
}


@pytest.mark.parametrize(
    "name,template,value,expected",
    [
        (
            "SAM synthetic Version resource keeps the dotted logical id together",
            _sam_template,
            ["Lambda", "Version.FunctionArn"],
            ["Lambda.Version", "FunctionArn"],
        ),
        (
            "SAM synthetic Alias resource keeps the dotted logical id together",
            _sam_template,
            ["Lambda", "Alias.Arn"],
            ["Lambda.Alias", "Arn"],
        ),
        (
            "List form with the dotted logical id already intact is unchanged",
            _sam_template,
            ["Lambda.Version", "FunctionArn"],
            ["Lambda.Version", "FunctionArn"],
        ),
        (
            "A plain attribute on the function itself is unchanged",
            _sam_template,
            ["Lambda", "Arn"],
            ["Lambda", "Arn"],
        ),
        (
            "No matching synthetic resource leaves the split unchanged",
            _template,
            ["MyBucket", "Foo.Bar"],
            ["MyBucket", "Foo.Bar"],
        ),
        (
            "A resolved (non string) resource name is left untouched",
            _sam_template,
            [{"Ref": "Lambda"}, "Version.FunctionArn"],
            [{"Ref": "Lambda"}, "Version.FunctionArn"],
        ),
    ],
    indirect=["template"],
)
def test_resolve_sam_getatt(name, value, expected, validator, rule):
    assert rule._resolve_sam_getatt(value, validator) == expected, (
        f"Test {name!r} got {rule._resolve_sam_getatt(value, validator)!r}"
    )
