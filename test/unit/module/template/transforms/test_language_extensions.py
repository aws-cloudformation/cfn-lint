"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from copy import deepcopy
from unittest import TestCase, mock

import cfnlint.template.transforms._language_extensions
from cfnlint.decode import convert_dict
from cfnlint.template import Template
from cfnlint.template.transforms._language_extensions import (
    _ForEach,
    _ForEachCollection,
    _ForEachValue,
    _ForEachValueFnFindInMap,
    _ResolveError,
    _Transform,
    _TypeError,
    _ValueError,
    language_extension,
)


class TestForEach(TestCase):
    def test_valid(self):
        _ForEach("key", [{"Ref": "Parameter"}, ["Foo", {"Ref": "Parameter"}], {}], {})
        _ForEach(
            "key", [{"Ref": "Parameter"}, {"Ref": "AWS::NotificationArns"}, {}], {}
        )
        _ForEach("key", ["AccountId", {"Ref": "AccountIds"}, {}], {})

    def test_wrong_type(self):
        with self.assertRaises(_TypeError):
            _ForEach("key", 1, {})

        with self.assertRaises(_TypeError):
            _ForEach("key", ["foo", []], {})

    def test_collection_type(self):
        with self.assertRaises(_TypeError):
            _ForEach("key", ["foo", "bar", {}], {})

        with self.assertRaises(_ValueError):
            _ForEach("key", ["foo", {"foo": "foo", "bar": "bar"}, {}], {})

    def test_identifier_type(self):
        with self.assertRaises(_TypeError):
            _ForEach("key", [[], "bar", {}], {})

        with self.assertRaises(_ValueError):
            _ForEach("key", [{"foo": "foo", "bar": "bar"}, "bar", {}], {})

    def test_output_type(self):
        with self.assertRaises(_TypeError):
            _ForEach("key", ["foo", ["bar"], []], {})


class TestForEachCollection(TestCase):
    def setUp(self) -> None:
        super().setUp()
        self.cfn = Template(
            "",
            {
                "Parameters": {
                    "AccountIds": {
                        "Type": "CommaDelimitedList",
                    },
                },
            },
            regions=["us-west-2"],
        )

    def test_valid(self):
        fec = _ForEachCollection({"Ref": "AccountIds"})
        self.assertListEqual(
            list(fec.values(self.cfn, {}, {})),
            [
                {"Fn::Select": [0, {"Ref": "AccountIds"}]},
                {"Fn::Select": [1, {"Ref": "AccountIds"}]},
            ],
        )
        self.assertListEqual(
            list(fec.values(self.cfn, {}, {"AccountIds": ["A", "B"]})),
            ["A", "B"],
        )


class TestFnIf(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict({})
        self.cfn = Template(
            filename="", template=self.template_obj, regions=["us-west-2"]
        )

    def test_fn_if(self):
        fe = _ForEachValue.create({"Fn::If": ["Name", "Foo", "Bar"]})
        with self.assertRaises(_ResolveError):
            fe.value(self.cfn)

    def test_bad_if(self):
        with self.assertRaises(_TypeError):
            _ForEachValue.create({"Fn::If": {}})

        with self.assertRaises(_TypeError):
            _ForEachValue.create({"Fn::If": ["Name"]})


class TestRef(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Parameters": {
                    "Random": {
                        "Type": "String",
                    },
                    "Environment": {
                        "Type": "String",
                        "Default": "Production",
                    },
                    "AllowedValue": {"Type": "String", "AllowedValues": ["Names"]},
                    "Subnets": {
                        "Type": "List<AWS::EC2::Subnet::Id>",
                        "Default": "subnet-12345678, subnet-87654321",
                    },
                    "SecurityGroups": {
                        "Type": "List<AWS::EC2::Subnet::Id>",
                        "AllowedValues": ["sg-12345678, sg-87654321"],
                    },
                    "AccountIds": {
                        "Type": "CommaDelimitedList",
                    },
                    "SSMParameter": {
                        "Type": "AWS::SSM::Parameter::Value<String>",
                        "Default": "/global/account/accounttype",
                        "AllowedValues": ["/global/account/accounttype"],
                    },
                },
            }
        )
        self.cfn = Template(
            filename="", template=self.template_obj, regions=["us-west-2"]
        )

    def test_ref(self):
        fe = _ForEachValue.create({"Ref": "AWS::Region"})
        self.assertEqual(fe.value(self.cfn), "us-west-2")

        fe = _ForEachValue.create({"Ref": "AWS::AccountId"})
        with self.assertRaises(_ResolveError):
            fe.value(self.cfn)

        with mock.patch(
            "cfnlint.template.transforms._language_extensions._ACCOUNT_ID",
            "123456789012",
        ):
            fe = _ForEachValue.create({"Ref": "AWS::AccountId"})
            self.assertEqual(fe.value(self.cfn), "123456789012")

        fe = _ForEachValue.create({"Ref": "AWS::NotificationARNs"})
        self.assertListEqual(
            fe.value(self.cfn), ["arn:aws:sns:us-west-2:123456789012:notification"]
        )

        fe = _ForEachValue.create({"Ref": "AWS::Partition"})
        self.assertEqual(fe.value(self.cfn), "aws")

        fe = _ForEachValue.create({"Ref": "AWS::StackId"})
        self.assertEqual(
            fe.value(self.cfn),
            "arn:aws:cloudformation:us-west-2:123456789012:stack/teststack/51af3dc0-da77-11e4-872e-1234567db123",
        )

        fe = _ForEachValue.create({"Ref": "AWS::StackName"})
        self.assertEqual(fe.value(self.cfn), "teststack")

        fe = _ForEachValue.create({"Ref": "AWS::URLSuffix"})
        self.assertEqual(fe.value(self.cfn), "amazonaws.com")

        fe = _ForEachValue.create({"Ref": "Subnets"})
        self.assertEqual(fe.value(self.cfn), ["subnet-12345678", "subnet-87654321"])

        fe = _ForEachValue.create({"Ref": "SecurityGroups"})
        self.assertEqual(fe.value(self.cfn), ["sg-12345678", "sg-87654321"])

        fe = _ForEachValue.create({"Ref": "AccountIds"})
        self.assertEqual(
            fe.value(self.cfn),
            [
                {"Fn::Select": [0, {"Ref": "AccountIds"}]},
                {"Fn::Select": [1, {"Ref": "AccountIds"}]},
            ],
        )

        fe = _ForEachValue.create({"Ref": "SSMParameter"})
        with self.assertRaises(_ResolveError):
            fe.value(self.cfn)

    def test_ref_partition_follows_region(self):
        cfn = Template(
            filename="", template=self.template_obj, regions=["us-iso-east-1"]
        )

        fe = _ForEachValue.create({"Ref": "AWS::Partition"})
        self.assertEqual(fe.value(cfn), "aws-iso")

        fe = _ForEachValue.create({"Ref": "AWS::URLSuffix"})
        self.assertEqual(fe.value(cfn), "c2s.ic.gov")


class TestFindInMap(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transforms": ["AWS::LanguageExtensions"],
                "Parameters": {
                    "MapName": {
                        "Type": "String",
                    },
                    "Environment": {
                        "Type": "String",
                        "Default": "Production",
                    },
                    "Key": {"Type": "String", "AllowedValues": ["Names"]},
                    "List": {"Type": "CommaDelimitedList", "Default": "foo,bar"},
                },
                "Mappings": {
                    "Bucket": {"Production": {"Names": ["foo", "bar"]}},
                    "AnotherBucket": {"Production": {"Names": ["a", "b"]}},
                    "Config": {
                        "DBInstances": {
                            "Development": "1",
                            "Stage": ["1", "2"],
                            "Production": ["1", "2", "3"],
                        },
                        "Instances": {
                            "Development": "A",
                            "Stage": ["A", "B"],
                            "Production": ["A", "B", "C"],
                        },
                    },
                },
            }
        )
        self.cfn = Template(
            filename="", template=self.template_obj, regions=["us-east-1"]
        )

    def test_mappings(self):
        fe = _ForEachValue.create({"Fn::FindInMap": ["Bucket", "Production", "Names"]})
        self.assertListEqual(fe.value(self.cfn), ["foo", "bar"])

        fe = _ForEachValue.create(
            {"Fn::FindInMap": ["Bucket", {"Ref": "Environment"}, "Names"]}
        )
        self.assertListEqual(fe.value(self.cfn), ["foo", "bar"])

        fe = _ForEachValue.create(
            {"Fn::FindInMap": ["Bucket", "Production", {"Ref": "Key"}]}
        )
        self.assertListEqual(fe.value(self.cfn), ["foo", "bar"])

        fe = _ForEachValue.create(
            {"Fn::FindInMap": ["Bucket", {"Ref": "Environment"}, {"Ref": "Key"}]}
        )
        self.assertListEqual(fe.value(self.cfn), ["foo", "bar"])

        fe = _ForEachValue.create(
            {"Fn::FindInMap": ["Bucket", {"Ref": "Environment"}, {"Ref": "Key"}]}
        )
        self.assertListEqual(fe.value(self.cfn), ["foo", "bar"])

        fe = _ForEachValue.create(
            {
                "Fn::FindInMap": [
                    {"Ref": "MapName"},
                    {"Ref": "MapName"},
                    {"Ref": "MapName"},
                    {"DefaultValue": ["one", "two"]},
                ]
            }
        )
        self.assertListEqual(fe.value(self.cfn), ["one", "two"])

        fe = _ForEachValue.create(
            {
                "Fn::FindInMap": [
                    {"Ref": "MapName"},
                    {"Ref": "MapName"},
                    {"Ref": "MapName"},
                    {"DefaultValue": {"Ref": "List"}},
                ]
            }
        )
        self.assertListEqual(fe.value(self.cfn), ["foo", "bar"])

        fe = _ForEachValue.create(
            {
                "Fn::FindInMap": [
                    {"Ref": "MapName"},
                    {"Ref": "Environment"},
                    {"Ref": "Key"},
                ]
            }
        )
        self.assertListEqual(fe.value(self.cfn), ["foo", "bar"])

    def test_bad_mappings(self):
        with self.assertRaises(_TypeError):
            _ForEachValueFnFindInMap("", {})

        with self.assertRaises(_ValueError):
            _ForEachValueFnFindInMap("", ["foo"])

        with self.assertRaises(_TypeError):
            _ForEachValueFnFindInMap("", ["", "", "", []])

        with self.assertRaises(_ValueError):
            _ForEachValueFnFindInMap("", ["", "", "", {"Default": "Bad"}])

        with self.assertRaises(_ValueError):
            _ForEachValueFnFindInMap("", ["", "", "", {"Foo": "Bar", "Bar": "Foo"}])

    def test_find_in_map_values_with_default(self):
        map = _ForEachValueFnFindInMap(
            "a", ["Bucket", {"Ref": "Foo"}, "Key", {"DefaultValue": "bar"}]
        )

        self.assertEqual(map.value(self.cfn, None, False, True), "bar")
        with self.assertRaises(_ResolveError):
            map.value(self.cfn, None, False, False)

    def test_find_in_map_values_not_found_with_default(self):
        map = _ForEachValueFnFindInMap(
            "a", ["Bucket", "Production", "DNE", {"DefaultValue": "bar"}]
        )

        self.assertEqual(map.value(self.cfn, None, False, True), "bar")
        with self.assertRaises(_ResolveError):
            map.value(self.cfn, None, False, False)

    def test_find_in_map_values_strings_without_default(self):
        map = _ForEachValueFnFindInMap("a", ["Bucket", "Production", "DNE"])

        with self.assertRaises(_ResolveError):
            map.value(self.cfn, None, False, True)

    def test_find_in_map_values_without_default(self):
        map = _ForEachValueFnFindInMap("a", ["Bucket", {"Ref": "Foo"}, "Key"])

        with self.assertRaises(_ResolveError):
            self.assertEqual(map.value(self.cfn, None, False, True), "bar")
        with self.assertRaises(_ResolveError):
            map.value(self.cfn, None, False, False)

    def test_second_key_resolution(self):
        map = _ForEachValueFnFindInMap("a", ["Config", {"Ref": "Value"}, "Production"])

        self.assertEqual(
            map.value(self.cfn, {"Value": "DBInstances"}, False, True), ["1", "2", "3"]
        )

        self.assertEqual(
            map.value(self.cfn, {"Value": "Instances"}, False, True), ["A", "B", "C"]
        )

    def test_find_in_map_values_without_default_resolve_error(self):
        map = _ForEachValueFnFindInMap(
            "a", ["Bucket", "Production", {"Ref": "SSMParameter"}]
        )

        self.assertEqual(map.value(self.cfn, None, False, True), ["foo", "bar"])

        map = _ForEachValueFnFindInMap(
            "a", ["Config", "DBInstances", {"Ref": "SSMParameter"}]
        )

        self.assertEqual(map.value(self.cfn, None, False, True), ["1", "2"])

    def test_mapping_not_found(self):
        map = _ForEachValueFnFindInMap(
            "a", ["Foo", {"Ref": "Foo"}, "Key", {"DefaultValue": "bar"}]
        )

        self.assertEqual(map.value(self.cfn, None, False, True), "bar")
        with self.assertRaises(_ResolveError):
            map.value(self.cfn, None, False, False)

    def test_two_mappings(self):
        template_obj = deepcopy(self.template_obj)
        template_obj["Mappings"]["Foo"] = {"Bar": {"Key": ["a", "b"]}}
        del template_obj["Parameters"]["Key"]["AllowedValues"]

        self.cfn = Template(filename="", template=template_obj, regions=["us-east-1"])

        fe = _ForEachValue.create({"Fn::FindInMap": [{"Ref": "MapName"}, "Bar", "Key"]})
        self.assertListEqual(fe.value(self.cfn), ["a", "b"])

        fe = _ForEachValue.create(
            {"Fn::FindInMap": [{"Ref": "MapName"}, {"Ref": "Key"}, "Key"]}
        )
        self.assertListEqual(fe.value(self.cfn), ["a", "b"])

        fe = _ForEachValue.create({"Fn::FindInMap": ["Foo", {"Ref": "Key"}, "Key"]})
        self.assertListEqual(fe.value(self.cfn), ["a", "b"])

        fe = _ForEachValue.create(
            {"Fn::FindInMap": [{"Ref": "MapName"}, {"Ref": "Key"}, {"Ref": "Key"}]}
        )
        with self.assertRaises(_ResolveError):
            fe.value(self.cfn)

        fe = _ForEachValue.create(
            {"Fn::FindInMap": ["Foo", {"Ref": "Key"}, {"Ref": "Key"}]}
        )
        with self.assertRaises(_ResolveError):
            fe.value(self.cfn)

    def test_account_id(self):
        cfnlint.template.transforms._language_extensions._ACCOUNT_ID = None

        with mock.patch(
            "cfnlint.template.transforms._language_extensions._ACCOUNT_ID", None
        ):
            self.assertIsNone(
                cfnlint.template.transforms._language_extensions._ACCOUNT_ID
            )
            fe = _ForEachValueFnFindInMap(
                "a",
                [
                    "Bucket",
                    {"Ref": "AWS::AccountId"},
                    "Names",
                ],
            )
            self.assertListEqual(fe.value(self.cfn), ["foo", "bar"])

            self.assertEqual(
                cfnlint.template.transforms._language_extensions._ACCOUNT_ID,
                "Production",
            )


class TestTransform(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transforms": ["AWS::LanguageExtensions"],
                "Mappings": {
                    "Bucket": {
                        "Outputs": {
                            "Attributes": [
                                "Arn",
                                "DomainName",
                            ],
                        },
                    },
                },
                "Resources": {
                    "Fn::ForEach::Buckets": [
                        "Identifier",
                        ["A", "B"],
                        {
                            "S3Bucket${Identifier}": {
                                "Type": "AWS::S3::Bucket",
                                "Properties": {
                                    "BucketName": {
                                        "Fn::Sub": "bucket-name-${Identifier}"
                                    },
                                },
                            }
                        },
                    ],
                    "Fn::ForEach::SpecialCharacters": [
                        "Identifier",
                        ["a-b", "c-d"],
                        {
                            "S3Bucket&{Identifier}": {
                                "Type": "AWS::S3::Bucket",
                                "Properties": {
                                    "BucketName": {
                                        "Fn::Sub": "bucket-name-&{Identifier}"
                                    },
                                },
                            }
                        },
                    ],
                },
                "Outputs": {
                    "Fn::ForEach::BucketOutputs": [
                        "Identifier",
                        ["A", "B"],
                        {
                            "Fn::ForEach::Attribute": [
                                "Property",
                                {"Fn::FindInMap": ["Bucket", "Outputs", "Attributes"]},
                                {
                                    "S3Bucket${Identifier}${Property}": {
                                        "Value": {
                                            "Fn::GetAtt": [
                                                {
                                                    "Fn::Sub": [
                                                        "S3Bucket${Identifier}",
                                                        {},
                                                    ]
                                                },
                                                {"Ref": "Property"},
                                            ]
                                        },
                                    },
                                },
                            ],
                        },
                    ]
                },
            }
        )
        self.result = {
            "Mappings": {
                "Bucket": {
                    "Outputs": {
                        "Attributes": [
                            "Arn",
                            "DomainName",
                        ],
                    },
                },
            },
            "Outputs": {
                "S3BucketAArn": {
                    "Value": {
                        "Fn::GetAtt": ["S3BucketA", "Arn"],
                    }
                },
                "S3BucketADomainName": {
                    "Value": {
                        "Fn::GetAtt": ["S3BucketA", "DomainName"],
                    }
                },
                "S3BucketBArn": {
                    "Value": {
                        "Fn::GetAtt": ["S3BucketB", "Arn"],
                    }
                },
                "S3BucketBDomainName": {
                    "Value": {
                        "Fn::GetAtt": ["S3BucketB", "DomainName"],
                    }
                },
            },
            "Resources": {
                "S3BucketA": {
                    "Properties": {
                        "BucketName": "bucket-name-A",
                    },
                    "Type": "AWS::S3::Bucket",
                },
                "S3BucketB": {
                    "Properties": {
                        "BucketName": "bucket-name-B",
                    },
                    "Type": "AWS::S3::Bucket",
                },
                "S3Bucketab": {
                    "Properties": {
                        "BucketName": "bucket-name-ab",
                    },
                    "Type": "AWS::S3::Bucket",
                },
                "S3Bucketcd": {
                    "Properties": {
                        "BucketName": "bucket-name-cd",
                    },
                    "Type": "AWS::S3::Bucket",
                },
            },
            "Transforms": ["AWS::LanguageExtensions"],
        }

        return super().setUp()

    def test_transform(self):
        cfn = Template(filename="", template=self.template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        self.assertDictEqual(
            template,
            self.result,
            template,
        )

    def test_transform_findinmap_function(self):
        template_obj = deepcopy(self.template_obj)
        parameters = {"Key2": {"Type": "String", "Default": "Attributes"}}
        template_obj["Parameters"] = parameters

        nested_set(
            template_obj,
            [
                "Outputs",
                "Fn::ForEach::BucketOutputs",
                2,
                "Fn::ForEach::Attribute",
                1,
                "Fn::FindInMap",
                2,
            ],
            {"Ref": "Key2"},
        )
        cfn = Template(filename="", template=template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])

        result = deepcopy(self.result)
        result["Parameters"] = parameters
        self.assertDictEqual(
            template,
            result,
        )

    def test_transform_list_parameter(self):
        template_obj = deepcopy(self.template_obj)
        parameters = {"AccountIds": {"Type": "CommaDelimitedList"}}
        template_obj["Parameters"] = parameters

        nested_set(
            template_obj,
            [
                "Resources",
                "Fn::ForEach::SpecialCharacters",
                1,
            ],
            {"Ref": "AccountIds"},
        )
        nested_set(
            template_obj,
            [
                "Resources",
                "Fn::ForEach::SpecialCharacters",
                2,
            ],
            {
                "S3Bucket&{Identifier}": {
                    "Type": "AWS::S3::Bucket",
                    "Properties": {
                        "BucketName": {"Ref": "Identifier"},
                        "Tags": [
                            {"Key": "Name", "Value": {"Fn::Sub": "Name-${Identifier}"}},
                        ],
                    },
                }
            },
        )
        cfn = Template(filename="", template=template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])

        result = deepcopy(self.result)
        result["Parameters"] = parameters
        result["Resources"]["S3Bucket5096"] = {
            "Properties": {
                "BucketName": {"Fn::Select": [1, {"Ref": "AccountIds"}]},
                "Tags": [
                    {
                        "Key": "Name",
                        "Value": "Name-5096",
                    },
                ],
            },
            "Type": "AWS::S3::Bucket",
        }
        result["Resources"]["S3Bucketa72a"] = {
            "Properties": {
                "BucketName": {"Fn::Select": [0, {"Ref": "AccountIds"}]},
                "Tags": [
                    {
                        "Key": "Name",
                        "Value": "Name-a72a",
                    },
                ],
            },
            "Type": "AWS::S3::Bucket",
        }
        del result["Resources"]["S3Bucketab"]
        del result["Resources"]["S3Bucketcd"]
        self.assertDictEqual(
            template,
            result,
        )

    def test_bad_collection_ref(self):
        template_obj = deepcopy(self.template_obj)
        nested_set(
            template_obj,
            ["Resources", "Fn::ForEach::Buckets", 1],
            ["A", {"Ref": "Foo"}],
        )
        template_obj["Outputs"] = {}
        cfn = Template(filename="", template=template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        self.assertTrue(len(template["Resources"]) == 4)
        self.assertTrue("S3BucketA" in template["Resources"])

    def test_duplicate_key(self):
        template_obj = deepcopy(self.template_obj)
        template_obj["Resources"]["S3BucketA"] = {"Type": "AWS::S3::Bucket"}
        template_obj["Outputs"] = {}
        cfn = Template(filename="", template=template_obj, regions=["us-east-1"])
        cfn.transform_pre["Fn::ForEach"] = []
        transform = _Transform()
        with self.assertRaises(_ValueError):
            transform.transform(cfn)

    def test_transform_error(self):
        template_obj = deepcopy(self.template_obj)
        template_obj["Resources"]["Fn::ForEach::Buckets"].append("foo")
        cfn = Template(filename="", template=template_obj, regions=["us-east-1"])

        matches, template = language_extension(cfn)

        self.assertIsNone(template)
        self.assertEqual(len(matches), 1)

    def test_bad_mapping(self):
        template_obj = deepcopy(self.template_obj)
        nested_set(
            template_obj,
            [
                "Resources",
                "Fn::ForEach::Buckets",
                2,
                "S3Bucket${Identifier}",
                "Properties",
                "Tags",
            ],
            [{"Key": "Foo", "Value": {"Fn::FindInMap": ["Bucket", "Tags", "Key"]}}],
        )
        cfn = Template(filename="", template=template_obj, regions=["us-east-1"])

        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        self.assertListEqual(
            template["Resources"]["S3BucketA"]["Properties"]["Tags"],
            [{"Key": "Foo", "Value": {"Fn::FindInMap": ["Bucket", "Tags", "Key"]}}],
        )

    def test_getatt_not_a_list(self):
        template_obj = deepcopy(self.template_obj)
        nested_set(
            template_obj,
            [
                "Outputs",
                "Fn::ForEach::BucketOutputs",
                2,
                "Fn::ForEach::Attribute",
                2,
                "S3Bucket${Identifier}${Property}",
                "Value",
            ],
            {"Fn::GetAtt": {"Fn::FindInMap": ["Bucket", "Outputs", "Attributes"]}},
        )
        cfn = Template(filename="", template=template_obj, regions=["us-east-1"])

        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        self.assertDictEqual(
            template["Outputs"]["S3BucketAArn"]["Value"],
            {"Fn::GetAtt": {"Fn::FindInMap": ["Bucket", "Outputs", "Attributes"]}},
        )


class TestTransformValues(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Mappings": {
                    "111111111111": {
                        "A": {"AppName": "appa-dev"},
                        "B": {"AppName": "appb-dev"},
                    },
                    "222222222222": {
                        "A": {"AppName": "appa-qa"},
                        "B": {"AppName": "appb-qa"},
                    },
                },
                "Resources": {
                    "Fn::ForEach::Regions": [
                        "Region",
                        ["A"],
                        {
                            "${Region}Role": {
                                "Type": "AWS::IAM::Role",
                                "Properties": {
                                    "RoleName": {
                                        "Fn::Sub": [
                                            "${appname}",
                                            {
                                                "appname": {
                                                    "Fn::FindInMap": [
                                                        {"Ref": "AWS::AccountId"},
                                                        {"Ref": "Region"},
                                                        "AppName",
                                                    ]
                                                }
                                            },
                                        ]
                                    },
                                    "AssumeRolePolicyDocument": {
                                        "Version": "2012-10-17",
                                        "Statement": [
                                            {
                                                "Effect": "Allow",
                                                "Principal": {
                                                    "Service": ["ec2.amazonaws.com"]
                                                },
                                                "Action": ["sts:AssumeRole"],
                                            }
                                        ],
                                    },
                                    "Path": "/",
                                },
                            }
                        },
                    ],
                    "Fn::ForEach::NewRegions": [
                        "Region",
                        ["B"],
                        {
                            "${Region}Role": {
                                "Type": "AWS::IAM::Role",
                                "Properties": {
                                    "RoleName": {
                                        "Fn::Sub": [
                                            "${appname}",
                                            {
                                                "appname": {
                                                    "Fn::FindInMap": [
                                                        {"Ref": "AWS::AccountId"},
                                                        {"Ref": "Region"},
                                                        "AppName",
                                                    ]
                                                }
                                            },
                                        ]
                                    },
                                    "AssumeRolePolicyDocument": {
                                        "Version": "2012-10-17",
                                        "Statement": [
                                            {
                                                "Effect": "Allow",
                                                "Principal": {
                                                    "Service": ["ec2.amazonaws.com"]
                                                },
                                                "Action": ["sts:AssumeRole"],
                                            }
                                        ],
                                    },
                                    "Path": "/",
                                },
                            }
                        },
                    ],
                },
            }
        )

        self.result = {
            "Mappings": {
                "111111111111": {
                    "A": {"AppName": "appa-dev"},
                    "B": {"AppName": "appb-dev"},
                },
                "222222222222": {
                    "A": {"AppName": "appa-qa"},
                    "B": {"AppName": "appb-qa"},
                },
            },
            "Resources": {
                "ARole": {
                    "Properties": {
                        "AssumeRolePolicyDocument": {
                            "Statement": [
                                {
                                    "Action": ["sts:AssumeRole"],
                                    "Effect": "Allow",
                                    "Principal": {"Service": ["ec2.amazonaws.com"]},
                                }
                            ],
                            "Version": "2012-10-17",
                        },
                        "Path": "/",
                        "RoleName": {
                            "Fn::Sub": ["${appname}", {"appname": "appa-dev"}]
                        },
                    },
                    "Type": "AWS::IAM::Role",
                },
                "BRole": {
                    "Properties": {
                        "AssumeRolePolicyDocument": {
                            "Statement": [
                                {
                                    "Action": ["sts:AssumeRole"],
                                    "Effect": "Allow",
                                    "Principal": {"Service": ["ec2.amazonaws.com"]},
                                }
                            ],
                            "Version": "2012-10-17",
                        },
                        "Path": "/",
                        "RoleName": {
                            "Fn::Sub": ["${appname}", {"appname": "appb-dev"}]
                        },
                    },
                    "Type": "AWS::IAM::Role",
                },
            },
            "Transform": ["AWS::LanguageExtensions"],
        }

    def test_transform(self):
        self.maxDiff = None
        cfn = Template(filename="", template=self.template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        self.assertDictEqual(
            template,
            self.result,
            template,
        )


def nested_set(dic, keys, value):
    for key in keys[:-1]:
        if isinstance(key, str):
            dic = dic.setdefault(key, {})
        if isinstance(key, int):
            dic = dic[key]
    dic[keys[-1]] = value


class TestTransformValueAccountId(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Mappings": {
                    "Accounts": {
                        "111111111111": {"AppName": ["A", "B"]},
                        "222222222222": {"AppName": ["C", "D"]},
                    },
                },
                "Resources": {
                    "Fn::ForEach::Regions": [
                        "AppName",
                        {
                            "Fn::FindInMap": [
                                "Accounts",
                                {"Ref": "AWS::AccountId"},
                                "AppName",
                            ]
                        },
                        {
                            "${AppName}Role": {
                                "Type": "AWS::IAM::Role",
                                "Properties": {
                                    "RoleName": {"Ref": "AppName"},
                                    "AssumeRolePolicyDocument": {
                                        "Version": "2012-10-17",
                                        "Statement": [
                                            {
                                                "Effect": "Allow",
                                                "Principal": {
                                                    "Service": ["ec2.amazonaws.com"]
                                                },
                                                "Action": ["sts:AssumeRole"],
                                            }
                                        ],
                                    },
                                    "Path": "/",
                                },
                            }
                        },
                    ],
                },
            }
        )

        self.result = {
            "Mappings": {
                "Accounts": {
                    "111111111111": {"AppName": ["A", "B"]},
                    "222222222222": {"AppName": ["C", "D"]},
                },
            },
            "Resources": {
                "ARole": {
                    "Properties": {
                        "AssumeRolePolicyDocument": {
                            "Statement": [
                                {
                                    "Action": ["sts:AssumeRole"],
                                    "Effect": "Allow",
                                    "Principal": {"Service": ["ec2.amazonaws.com"]},
                                }
                            ],
                            "Version": "2012-10-17",
                        },
                        "Path": "/",
                        "RoleName": "A",
                    },
                    "Type": "AWS::IAM::Role",
                },
                "BRole": {
                    "Properties": {
                        "AssumeRolePolicyDocument": {
                            "Statement": [
                                {
                                    "Action": ["sts:AssumeRole"],
                                    "Effect": "Allow",
                                    "Principal": {"Service": ["ec2.amazonaws.com"]},
                                }
                            ],
                            "Version": "2012-10-17",
                        },
                        "Path": "/",
                        "RoleName": "B",
                    },
                    "Type": "AWS::IAM::Role",
                },
            },
            "Transform": ["AWS::LanguageExtensions"],
        }

    def test_transform(self):
        self.maxDiff = None
        cfn = Template(filename="", template=self.template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        self.assertDictEqual(
            template,
            self.result,
            template,
        )


class TestTransformValueEmptyList(TestCase):
    def setUp(self) -> None:
        cfnlint.template.transforms._language_extensions._ACCOUNT_ID = None

        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Mappings": {
                    "Accounts": {
                        "111111111111": {"AppName": []},
                    },
                },
                "Resources": {
                    "Fn::ForEach::Regions": [
                        "AppName",
                        {
                            "Fn::FindInMap": [
                                "Accounts",
                                {"Ref": "AWS::AccountId"},
                                "AppName",
                            ]
                        },
                        {
                            "${AppName}Role": {
                                "Type": "AWS::IAM::Role",
                                "Properties": {
                                    "RoleName": {"Ref": "AppName"},
                                    "AssumeRolePolicyDocument": {
                                        "Version": "2012-10-17",
                                        "Statement": [
                                            {
                                                "Effect": "Allow",
                                                "Principal": {
                                                    "Service": ["ec2.amazonaws.com"]
                                                },
                                                "Action": ["sts:AssumeRole"],
                                            }
                                        ],
                                    },
                                    "Path": "/",
                                },
                            }
                        },
                    ],
                },
            }
        )

        self.result = {
            "Mappings": {
                "Accounts": {
                    "111111111111": {"AppName": []},
                },
            },
            "Resources": {},
            "Transform": ["AWS::LanguageExtensions"],
        }

    def test_transform(self):
        self.maxDiff = None
        with mock.patch(
            "cfnlint.template.transforms._language_extensions._ACCOUNT_ID", None
        ):
            cfn = Template(
                filename="", template=self.template_obj, regions=["us-east-1"]
            )
            matches, template = language_extension(cfn)
            self.assertListEqual(matches, [])
            self.assertDictEqual(
                template,
                self.result,
                template,
            )


class TestTransformValueOneEmpty(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Mappings": {
                    "Accounts": {
                        "111111111111": {"AppName": []},
                        "222222222222": {"AppName": ["C", "D"]},
                        "333333333333": {"AppName": []},
                    },
                },
                "Resources": {
                    "Fn::ForEach::Regions": [
                        "AppName",
                        {
                            "Fn::FindInMap": [
                                "Accounts",
                                {"Ref": "AWS::AccountId"},
                                "AppName",
                            ]
                        },
                        {
                            "${AppName}Role": {
                                "Type": "AWS::IAM::Role",
                                "Properties": {
                                    "RoleName": {"Ref": "AppName"},
                                    "AssumeRolePolicyDocument": {
                                        "Version": "2012-10-17",
                                        "Statement": [
                                            {
                                                "Effect": "Allow",
                                                "Principal": {
                                                    "Service": ["ec2.amazonaws.com"]
                                                },
                                                "Action": ["sts:AssumeRole"],
                                            }
                                        ],
                                    },
                                    "Path": "/",
                                },
                            }
                        },
                    ],
                },
            }
        )

        self.result = {
            "Mappings": {
                "Accounts": {
                    "111111111111": {"AppName": []},
                    "222222222222": {"AppName": ["C", "D"]},
                    "333333333333": {"AppName": []},
                },
            },
            "Resources": {
                "CRole": {
                    "Properties": {
                        "AssumeRolePolicyDocument": {
                            "Statement": [
                                {
                                    "Action": ["sts:AssumeRole"],
                                    "Effect": "Allow",
                                    "Principal": {"Service": ["ec2.amazonaws.com"]},
                                }
                            ],
                            "Version": "2012-10-17",
                        },
                        "Path": "/",
                        "RoleName": "C",
                    },
                    "Type": "AWS::IAM::Role",
                },
                "DRole": {
                    "Properties": {
                        "AssumeRolePolicyDocument": {
                            "Statement": [
                                {
                                    "Action": ["sts:AssumeRole"],
                                    "Effect": "Allow",
                                    "Principal": {"Service": ["ec2.amazonaws.com"]},
                                }
                            ],
                            "Version": "2012-10-17",
                        },
                        "Path": "/",
                        "RoleName": "D",
                    },
                    "Type": "AWS::IAM::Role",
                },
            },
            "Transform": ["AWS::LanguageExtensions"],
        }

    def test_transform(self):
        self.maxDiff = None
        with mock.patch(
            "cfnlint.template.transforms._language_extensions._ACCOUNT_ID", None
        ):
            cfn = Template(
                filename="", template=self.template_obj, regions=["us-east-1"]
            )
            matches, template = language_extension(cfn)
            self.assertListEqual(matches, [])
            self.assertDictEqual(
                template,
                self.result,
                template,
            )


class TestTransformValueIsStringInMap(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Mappings": {
                    "EngineMap": {
                        "8.0.mysql-aurora.3.07.0": {
                            "Engine": "aurora-mysql",
                            "EngineVersion": "8.0.mysql_aurora.3.07.0",
                        },
                        "aurora-postgresql-15.10": {
                            "Engine": "aurora-postgresql",
                            "EngineVersion": "15.10",
                        },
                    }
                },
                "Resources": {
                    "DBCluster": {
                        "Type": "AWS::RDS::DBCluster",
                        "Properties": {
                            "Engine": {
                                "Fn::FindInMap": [
                                    "EngineMap",
                                    {"Ref": "Engine"},
                                    "Engine",
                                ]
                            },
                            "EngineVersion": {
                                "Fn::FindInMap": [
                                    "EngineMap",
                                    {"Ref": "Engine"},
                                    "EngineVersion",
                                ]
                            },
                        },
                    }
                },
            }
        )

        self.result = {
            "Mappings": {
                "EngineMap": {
                    "8.0.mysql-aurora.3.07.0": {
                        "Engine": "aurora-mysql",
                        "EngineVersion": "8.0.mysql_aurora.3.07.0",
                    },
                    "aurora-postgresql-15.10": {
                        "Engine": "aurora-postgresql",
                        "EngineVersion": "15.10",
                    },
                }
            },
            "Resources": {
                "DBCluster": {
                    "Type": "AWS::RDS::DBCluster",
                    "Properties": {
                        "Engine": "aurora-postgresql",
                        "EngineVersion": "15.10",
                    },
                }
            },
            "Transform": ["AWS::LanguageExtensions"],
        }

    def test_transform(self):
        self.maxDiff = None
        with mock.patch(
            "cfnlint.template.transforms._language_extensions._ACCOUNT_ID", None
        ):
            cfn = Template(
                filename="", template=self.template_obj, regions=["us-east-1"]
            )
            matches, template = language_extension(cfn)
            self.assertListEqual(matches, [])
            self.assertDictEqual(
                template,
                self.result,
                template,
            )


class TestTransformFnIfWithFunctionCondition(TestCase):
    """Test that Fn::If with a function in the condition position is not resolved"""

    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Conditions": {
                    "Fn::ForEach::CondLoop": [
                        "Identifier",
                        ["1"],
                        {
                            "Condition${Identifier}": {
                                "Fn::Not": [{"Fn::Equals": ["-", "-"]}]
                            }
                        },
                    ]
                },
                "Resources": {
                    "Fn::ForEach::ResLoop": [
                        "Identifier",
                        ["1"],
                        {
                            "Resource${Identifier}": {
                                "Type": "AWS::SSM::Parameter",
                                "Properties": {
                                    "Type": "String",
                                    "Value": {
                                        "Fn::If": [
                                            {"Fn::Sub": "Condition${Identifier}"},
                                            1,
                                            2,
                                        ]
                                    },
                                },
                            }
                        },
                    ]
                },
            }
        )

    def test_transform(self):
        with mock.patch(
            "cfnlint.template.transforms._language_extensions._ACCOUNT_ID", None
        ):
            cfn = Template(
                filename="", template=self.template_obj, regions=["us-east-1"]
            )
            matches, template = language_extension(cfn)
            self.assertListEqual(matches, [])
            # The Fn::Sub in the condition position should NOT be resolved
            fn_if = template["Resources"]["Resource1"]["Properties"]["Value"]["Fn::If"]
            self.assertIsInstance(fn_if[0], dict)
            self.assertIn("Fn::Sub", fn_if[0])
            # But the true/false branches should still be walked
            self.assertEqual(fn_if[1], 1)
            self.assertEqual(fn_if[2], 2)


class TestTransformFnIfWithStringCondition(TestCase):
    """Test Fn::If with a string condition name is resolved"""

    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Conditions": {
                    "Fn::ForEach::CondLoop": [
                        "Identifier",
                        ["1"],
                        {
                            "Condition${Identifier}": {
                                "Fn::Not": [{"Fn::Equals": ["-", "-"]}]
                            }
                        },
                    ]
                },
                "Resources": {
                    "Fn::ForEach::ResLoop": [
                        "Identifier",
                        ["1"],
                        {
                            "Resource${Identifier}": {
                                "Type": "AWS::SSM::Parameter",
                                "Properties": {
                                    "Type": "String",
                                    "Value": {
                                        "Fn::If": [
                                            "Condition${Identifier}",
                                            1,
                                            2,
                                        ]
                                    },
                                },
                            }
                        },
                    ]
                },
            }
        )

    def test_transform(self):
        with mock.patch(
            "cfnlint.template.transforms._language_extensions._ACCOUNT_ID", None
        ):
            cfn = Template(
                filename="", template=self.template_obj, regions=["us-east-1"]
            )
            matches, template = language_extension(cfn)
            self.assertListEqual(matches, [])
            fn_if = template["Resources"]["Resource1"]["Properties"]["Value"]["Fn::If"]
            # String condition name should NOT be resolved — CloudFormation
            # does not support variable substitution in Fn::If condition names
            self.assertEqual(fn_if[0], "Condition${Identifier}")
            self.assertEqual(fn_if[1], 1)
            self.assertEqual(fn_if[2], 2)


class TestTransformSubWithUnderscoreVariable(TestCase):
    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transforms": ["AWS::LanguageExtensions"],
                "Resources": {
                    "Bucket": {
                        "Type": "AWS::S3::Bucket",
                        "Properties": {
                            "BucketName": {
                                "Fn::Sub": [
                                    "${Bucket_Arn}/*",
                                    {
                                        "Bucket_Arn": {
                                            "Fn::GetAtt": [
                                                "Bucket",
                                                "Arn",
                                            ]
                                        }
                                    },
                                ]
                            },
                        },
                    },
                },
            }
        )
        return super().setUp()

    def test_transform(self):
        cfn = Template(filename="", template=self.template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        bucket_name = template["Resources"]["Bucket"]["Properties"]["BucketName"]
        self.assertIn("Fn::Sub", bucket_name)
        self.assertEqual(bucket_name["Fn::Sub"][0], "${Bucket_Arn}/*")
        self.assertIn("Bucket_Arn", bucket_name["Fn::Sub"][1])


class TestTransformFindInMapDistinctObjects(TestCase):
    """Regression test for issue #4697 (W1101 false positive).

    Two Fn::FindInMap calls that resolve to the same mapping entry must not
    share object identity in the transformed template. Shared identity looks
    like a YAML alias to rule W1101 and produces a false positive.
    """

    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Mappings": {
                    "FooMap": {
                        "TopKey": {
                            "SecondKey": [0],
                        },
                    },
                },
                "Resources": {
                    "NoOp": {
                        "Type": "AWS::CloudFormation::WaitConditionHandle",
                        "Metadata": {
                            "A": {"Fn::FindInMap": ["FooMap", "TopKey", "SecondKey"]},
                            "B": {"Fn::FindInMap": ["FooMap", "TopKey", "SecondKey"]},
                        },
                    },
                },
            }
        )
        return super().setUp()

    def test_transform(self):
        cfn = Template(filename="", template=self.template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        metadata = template["Resources"]["NoOp"]["Metadata"]
        # Both resolve to the mapping value [0] ...
        self.assertEqual(metadata["A"], [0])
        self.assertEqual(metadata["B"], [0])
        # ... but must be independent objects, not a shared reference (which
        # would trip W1101 and let a mutation of one bleed into the other).
        self.assertIsNot(metadata["A"], metadata["B"])
        self.assertIsNot(
            metadata["A"],
            template["Mappings"]["FooMap"]["TopKey"]["SecondKey"],
        )


class TestTransformRefDistinctObjects(TestCase):
    """Regression test for the Fn::ForEach Ref variant of issue #4697.

    Two Refs to the same loop parameter that resolves to a dict/list must not
    share object identity in the transformed template, or W1101 reports a
    YAML-alias false positive.
    """

    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Parameters": {
                    "Names": {"Type": "CommaDelimitedList"},
                },
                "Resources": {
                    "Fn::ForEach::Loop": [
                        "Name",
                        {"Ref": "Names"},
                        {
                            "Bucket${Name}": {
                                "Type": "AWS::S3::Bucket",
                                "Properties": {
                                    "Tags": [
                                        {"Key": "a", "Value": {"Ref": "Name"}},
                                        {"Key": "b", "Value": {"Ref": "Name"}},
                                    ]
                                },
                            }
                        },
                    ]
                },
            }
        )
        return super().setUp()

    def test_transform(self):
        cfn = Template(filename="", template=self.template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        buckets = [
            r for r in template["Resources"].values() if r["Type"] == "AWS::S3::Bucket"
        ]
        self.assertTrue(buckets, "expected the ForEach to expand into buckets")
        for bucket in buckets:
            tags = bucket["Properties"]["Tags"]
            # Both Values resolve to the same parameter ...
            self.assertEqual(tags[0]["Value"], tags[1]["Value"])
            # ... but must be independent objects, not a shared reference.
            self.assertIsNot(tags[0]["Value"], tags[1]["Value"])


class TestTransformNestedRefResolvesParameter(TestCase):
    """Cover the dict-form Ref path where a Ref value resolves to a parameter.

    ``{"Ref": {"Ref": "Ptr"}}`` walks the inner Ref to a string that is itself
    a loop parameter name, so the outer Ref resolves to that parameter's value.
    """

    def setUp(self) -> None:
        self.template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Resources": {
                    "Fn::ForEach::Outer": [
                        "Ptr",
                        ["Name"],
                        {
                            "Fn::ForEach::Inner": [
                                "Name",
                                ["hello"],
                                {
                                    "Res${Name}": {
                                        "Type": "AWS::SNS::Topic",
                                        "Properties": {
                                            "TopicName": {"Ref": {"Ref": "Ptr"}}
                                        },
                                    }
                                },
                            ]
                        },
                    ]
                },
            }
        )
        return super().setUp()

    def test_transform(self):
        cfn = Template(filename="", template=self.template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        self.assertEqual(
            template["Resources"]["Reshello"]["Properties"]["TopicName"],
            "hello",
        )


class TestTransformFalsyAndNonStringValues(TestCase):
    def _transform(self, collection):
        template_obj = convert_dict(
            {
                "Transform": ["AWS::LanguageExtensions"],
                "Resources": {
                    "Fn::ForEach::Topics": [
                        "Id",
                        collection,
                        {
                            "Topic&{Id}": {
                                "Type": "AWS::SNS::Topic",
                                "Properties": {
                                    "DisplayName": {"Ref": "Id"},
                                    "TopicName": {"Fn::Sub": "topic-${Id}"},
                                },
                            }
                        },
                    ]
                },
            }
        )
        cfn = Template(filename="", template=template_obj, regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertListEqual(matches, [])
        return template["Resources"]

    def test_values(self):
        for collection, expected in [
            (["", "b"], [("Topic", ""), ("Topicb", "b")]),
            ([0, 1], [("Topic0", "0"), ("Topic1", "1")]),
            ([1.5, 2], [("Topic15", "1.5"), ("Topic2", "2")]),
            ([True, False], [("Topictrue", "true"), ("Topicfalse", "false")]),
        ]:
            with self.subTest(collection=collection):
                resources = self._transform(collection)
                self.assertListEqual(
                    [(k, v["Properties"]["TopicName"]) for k, v in resources.items()],
                    [(k, f"topic-{s}") for k, s in expected],
                )
                self.assertListEqual(
                    [v["Properties"]["DisplayName"] for v in resources.values()],
                    collection,
                )


class TestForEachExpansionLimit(TestCase):
    @staticmethod
    def _template(outer, inner=None, body_size=1):
        body = {"Type": "AWS::S3::Bucket", "Properties": {"Tags": ["x"] * body_size}}
        if inner is None:
            output = {"Bucket${N}": body}
        else:
            output = {
                "Fn::ForEach::Inner": [
                    "M",
                    [f"m{i}" for i in range(inner)],
                    {"Bucket${N}${M}": body},
                ]
            }
        return {
            "Transform": "AWS::LanguageExtensions",
            "Resources": {
                "Fn::ForEach::Outer": ["N", [f"n{i}" for i in range(outer)], output]
            },
        }

    def test_under_limit(self):
        cfn = Template("", self._template(5), regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertEqual(matches, [])
        self.assertEqual(
            sorted(template["Resources"]), [f"Bucketn{i}" for i in range(5)]
        )

    def test_over_limit_single(self):
        cfn = Template("", self._template(40, body_size=10_000), regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertIsNone(template)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rule.id, "E0001")
        self.assertIn("Fn::ForEach expansion exceeds", matches[0].message)

    def test_over_limit_nested(self):
        cfn = Template(
            "", self._template(30, inner=30, body_size=400), regions=["us-east-1"]
        )
        matches, template = language_extension(cfn)
        self.assertIsNone(template)
        self.assertEqual(len(matches), 1)
        self.assertIn("Fn::ForEach expansion exceeds", matches[0].message)

    def test_nested_under_limit(self):
        cfn = Template("", self._template(10, inner=10), regions=["us-east-1"])
        matches, template = language_extension(cfn)
        self.assertEqual(matches, [])
        self.assertEqual(len(template["Resources"]), 100)

    def test_shared_value_counted_per_use(self):
        shared = ["x"] * 100
        body = {"Type": "AWS::S3::Bucket", "Properties": {"A": shared, "B": shared}}
        template = {
            "Transform": "AWS::LanguageExtensions",
            "Resources": {"Fn::ForEach::Outer": ["N", ["a", "b"], {"B${N}": body}]},
        }
        matches, result = language_extension(Template("", template, ["us-east-1"]))
        self.assertEqual(matches, [])
        self.assertEqual(sorted(result["Resources"]), ["Ba", "Bb"])


class TestFnJoinSplit(TestCase):
    def _template(self, collection):
        return Template(
            filename="",
            template=convert_dict(
                {
                    "Transform": ["AWS::LanguageExtensions"],
                    "Parameters": {
                        "BuildId": {"Type": "String", "Default": "a1-b2_c3"}
                    },
                    "Mappings": {"Names": {"20260101a1b2c3": {"Topics": ["A", "B"]}}},
                    "Resources": {
                        "Fn::ForEach::Topics": [
                            "Name",
                            collection,
                            {"Topic${Name}": {"Type": "AWS::SNS::Topic"}},
                        ]
                    },
                }
            ),
            regions=["us-east-1"],
        )

    def _join(self):
        return {
            "Fn::Join": [
                "",
                [
                    "20260101",
                    {
                        "Fn::Join": [
                            "",
                            {
                                "Fn::Split": [
                                    "_",
                                    {
                                        "Fn::Join": [
                                            "",
                                            {"Fn::Split": ["-", {"Ref": "BuildId"}]},
                                        ]
                                    },
                                ]
                            },
                        ]
                    },
                ],
            ]
        }

    def test_join_as_collection_item(self):
        matches, template = language_extension(self._template([self._join()]))
        self.assertListEqual(matches, [])
        self.assertListEqual(list(template["Resources"]), ["Topic20260101a1b2c3"])

    def test_join_as_find_in_map_key(self):
        collection = {"Fn::FindInMap": ["Names", self._join(), "Topics"]}
        matches, template = language_extension(self._template(collection))
        self.assertListEqual(matches, [])
        self.assertListEqual(list(template["Resources"]), ["TopicA", "TopicB"])

    def test_bad_join_and_split(self):
        for fn in ["Fn::Join", "Fn::Split"]:
            with self.assertRaises(_TypeError):
                _ForEachValue.create({fn: {}})
            with self.assertRaises(_TypeError):
                _ForEachValue.create({fn: [","]})

    def test_unresolvable_join_and_split(self):
        cfn = self._template([])
        for obj in [
            {"Fn::Join": [",", {"Ref": "AWS::NoValue"}]},
            {"Fn::Join": [",", [{"Ref": "AWS::NoValue"}]]},
            {"Fn::Join": [{"Ref": "AWS::NoValue"}, ["a"]]},
            {"Fn::Split": [",", {"Ref": "AWS::NoValue"}]},
            {"Fn::Split": [{"Ref": "AWS::NoValue"}, "a"]},
            {"Fn::Split": ["", "a,b"]},
        ]:
            with self.assertRaises(_ResolveError):
                _ForEachValue.create(obj).value(cfn)

    def test_find_in_map_malformed_mappings_and_unhashable_keys(self):
        cases = [
            # Non-dict or null Mappings
            (
                {"Mappings": None},
                {"Fn::FindInMap": ["Names", "Key", "Topics"]},
            ),
            (
                {"Mappings": ["not-a-dict"]},
                {"Fn::FindInMap": ["Names", "Key", "Topics"]},
            ),
            # Non-dict map entry
            (
                {"Mappings": {"Names": "not-a-dict"}},
                {"Fn::FindInMap": ["Names", "Key", "Topics"]},
            ),
            # Null or non-dict second-level mapping entry
            (
                {"Mappings": {"Names": {"Key": None}}},
                {"Fn::FindInMap": ["Names", "Key", "Topics"]},
            ),
            (
                {"Mappings": {"Names": {"Key": "not-a-dict"}}},
                {"Fn::FindInMap": ["Names", "Key", "Topics"]},
            ),
            # Unhashable top-level key
            (
                {"Mappings": {"Names": {"Key": {"Topics": ["A"]}}}},
                {"Fn::FindInMap": ["Names", {"Fn::Split": [",", "a,b"]}, "Topics"]},
            ),
            # Unhashable second-level key (top-level key resolves)
            (
                {"Mappings": {"Names": {"Key": {"Topics": ["A"]}}}},
                {"Fn::FindInMap": ["Names", "Key", {"Fn::Split": [",", "a,b"]}]},
            ),
            # Unhashable second-level key (top-level key fails to resolve)
            (
                {"Mappings": {"Names": {"Key": {"Topics": ["A"]}}}},
                {
                    "Fn::FindInMap": [
                        "Names",
                        {"Ref": "UnknownParam"},
                        {"Fn::Split": [",", "a,b"]},
                    ]
                },
            ),
        ]
        for tpl_dict, obj in cases:
            with self.subTest(tpl_dict=tpl_dict, obj=obj):
                cfn = Template(
                    filename="",
                    template=convert_dict(tpl_dict),
                    regions=["us-east-1"],
                )
                with self.assertRaises(_ResolveError):
                    _ForEachValue.create(obj).value(cfn)


class TestForEachValueRefParameterDefaults(TestCase):
    @staticmethod
    def _template(parameters):
        return Template(
            "",
            {
                "Transform": "AWS::LanguageExtensions",
                "Parameters": parameters,
                "Resources": {},
            },
            regions=["us-east-1"],
        )

    def test_falsy_default_not_skipped(self):
        cfn = self._template(
            {
                "ZeroParam": {"Type": "Number", "Default": 0, "AllowedValues": [1, 2]},
                "EmptyParam": {
                    "Type": "String",
                    "Default": "",
                    "AllowedValues": ["fallback"],
                },
                "ZeroStringParam": {
                    "Type": "String",
                    "Default": 0,
                    "AllowedValues": ["1"],
                },
                "EmptyListParam": {
                    "Type": "CommaDelimitedList",
                    "Default": "",
                },
                "StringListParam": {
                    "Type": "CommaDelimitedList",
                    "Default": "1",
                },
            }
        )
        for name, expected in [
            ("ZeroParam", "0"),
            ("EmptyParam", ""),
            ("ZeroStringParam", "0"),
            ("EmptyListParam", [""]),
            ("StringListParam", ["1"]),
        ]:
            with self.subTest(param=name):
                self.assertEqual(
                    _ForEachValue.create({"Ref": name}).value(cfn), expected
                )

    def test_find_in_map_fallback_when_default_key_missing(self):
        from cfnlint.api import lint

        template = """
Transform: AWS::LanguageExtensions
Parameters:
  Env:
    Type: String
    Default: ""
Mappings:
  EnvMap:
    prod:
      Retention: ["7", "14"]
    dev:
      Retention: ["1"]
Resources:
  Fn::ForEach::Logs:
    - Days
    - !FindInMap [EnvMap, !Ref Env, Retention]
    - Log${Days}:
        Type: AWS::Logs::LogGroup
        Properties:
          RetentionInDays: !Ref Days
"""
        matches = lint(template)
        self.assertEqual(matches, [])

    def test_find_in_map_four_args_uses_default_value_when_key_missing(self):
        for default_val in ("", "staging"):
            with self.subTest(default=default_val):
                cfn = Template(
                    "",
                    {
                        "Transform": "AWS::LanguageExtensions",
                        "Parameters": {
                            "Env": {"Type": "String", "Default": default_val},
                        },
                        "Mappings": {
                            "EnvMap": {
                                "prod": {"Retention": ["7", "14"]},
                                "dev": {"Retention": ["1"]},
                            }
                        },
                        "Resources": {},
                    },
                    regions=["us-east-1"],
                )
                self.assertEqual(
                    _ForEachValue.create(
                        {
                            "Fn::FindInMap": [
                                "EnvMap",
                                {"Ref": "Env"},
                                "Retention",
                                {"DefaultValue": ["30"]},
                            ]
                        }
                    ).value(cfn),
                    ["30"],
                )

    def test_find_in_map_only_params_does_not_fallback_invalid_loop_var(self):
        from cfnlint.api import lint

        template = """
Transform: AWS::LanguageExtensions
Mappings:
  EnvMap:
    prod:
      Retention: 7
Resources:
  Fn::ForEach::Logs:
    - Env
    - [invalid]
    - Log${Env}:
        Type: AWS::Logs::LogGroup
        Properties:
          RetentionInDays: !FindInMap [EnvMap, !Ref Env, Retention]
"""
        matches = lint(template)
        self.assertEqual([m.rule.id for m in matches], ["E1011"])

    def test_find_in_map_int_default_matches_string_key(self):
        cfn = Template(
            "",
            {
                "Transform": "AWS::LanguageExtensions",
                "Parameters": {
                    "Env": {"Type": "String", "Default": 0},
                },
                "Mappings": {
                    "EnvMap": {
                        "0": {"Topics": ["a", "b"]},
                        "1": {"Topics": ["c"]},
                    }
                },
                "Resources": {},
            },
            regions=["us-east-1"],
        )
        self.assertEqual(
            _ForEachValue.create(
                {"Fn::FindInMap": ["EnvMap", {"Ref": "Env"}, "Topics"]}
            ).value(cfn),
            ["a", "b"],
        )

    def test_malformed_parameters_raise_resolve_error(self):
        for parameters in [
            None,
            ["not-a-dict"],
            {"BadParam": "not-a-dict"},
            {"BadType": {"Type": 123, "Default": "a"}},
            {"BadAllowed": {"Type": "String", "AllowedValues": "not-a-list"}},
            {"NumListFalsyDefault": {"Type": "List<Number>", "Default": 0}},
            {"NumListTruthyDefault": {"Type": "List<Number>", "Default": 80}},
            {"CommaListIntDefault": {"Type": "CommaDelimitedList", "Default": 1}},
            {"CommaListAllowed": {"Type": "CommaDelimitedList", "AllowedValues": [42]}},
            {"BoolListDefault": {"Type": "List<Number>", "Default": True}},
            {"ListListDefault": {"Type": "CommaDelimitedList", "Default": [1, 2]}},
            {"BoolListAllowed": {"Type": "List<Number>", "AllowedValues": [True]}},
            {
                "ListListAllowed": {
                    "Type": "CommaDelimitedList",
                    "AllowedValues": [[1, 2]],
                }
            },
        ]:
            with self.subTest(parameters=parameters):
                cfn = self._template(parameters)
                name = next(iter(parameters)) if isinstance(parameters, dict) else "P"
                with self.assertRaises(_ResolveError):
                    _ForEachValue.create({"Ref": name}).value(cfn)
