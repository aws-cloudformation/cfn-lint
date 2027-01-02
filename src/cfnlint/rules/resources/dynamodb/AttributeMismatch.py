"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from cfnlint.rules import CloudFormationLintRule, RuleMatch


class AttributeMismatch(CloudFormationLintRule):
    """Check DynamoDB Attributes"""

    id = "E3039"
    shortdesc = "AttributeDefinitions / KeySchemas mismatch"
    description = (
        "Verify the set of Attributes in AttributeDefinitions and KeySchemas match"
    )
    source_url = "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-dynamodb-table.html"
    tags = ["resources", "dynamodb"]

    def __init__(self):
        """Init"""
        super().__init__()
        self.resource_property_types = ["AWS::DynamoDB::Table"]

    def _get_key_schema_attributes(self, key_schemas_sets):
        """Get Key Schema attributes"""
        keys = set()

        if not isinstance(key_schemas_sets, list):
            return keys

        for properties in key_schemas_sets:
            if not isinstance(properties, dict):
                continue
            attribute_name = properties.get("AttributeName")
            # None stands for a name that isn't known, such as a Ref
            keys.add(attribute_name if isinstance(attribute_name, str) else None)
        return keys

    def _get_attribute_secondary(self, property_sets):
        """Get the key schemas from secondary indexes"""
        keys = set()

        if not isinstance(property_sets, list):
            return keys

        for properties in property_sets:
            keys = keys.union(
                self._get_key_schema_attributes(properties.get("KeySchema", []))
            )

        return keys

    def _get_vector_index_attributes(self, vector_indexes):
        """Get the attributes a vector index declares in its SearchSchema"""
        keys = set()

        if not isinstance(vector_indexes, list):
            return keys

        for index in vector_indexes:
            if isinstance(index, dict):
                keys = keys.union(
                    self._get_key_schema_attributes(index.get("SearchSchema", []))
                )

        return keys

    def check_property_set(self, property_set, path):
        """Check a property set"""
        matches = []
        properties = property_set.get("Object")

        attribute_definitions = properties.get("AttributeDefinitions", [])
        key_schema = properties.get("KeySchema", [])
        gsi = properties.get("GlobalSecondaryIndexes", [])
        lsi = properties.get("LocalSecondaryIndexes", [])
        vector_indexes = properties.get("VectorIndexes", [])

        if not all(
            isinstance(p, list)
            for p in [attribute_definitions, key_schema, gsi, lsi, vector_indexes]
        ):
            return matches

        # other rules report the wrong type
        if not all(
            isinstance(item, dict)
            for item in [*attribute_definitions, *key_schema, *gsi, *lsi]
        ):
            return matches

        keys = set()
        attributes = set()

        for attribute in attribute_definitions:
            attribute_name = attribute.get("AttributeName")
            if isinstance(attribute_name, str):
                attributes.add(attribute_name)
            else:
                self.logger.info("attribute definitions is not using just strings")
                return matches

        keys = keys.union(self._get_key_schema_attributes(key_schema))
        keys = keys.union(self._get_attribute_secondary(gsi))
        keys = keys.union(self._get_attribute_secondary(lsi))
        keys = keys.union(self._get_vector_index_attributes(vector_indexes))

        if None in keys:
            self.logger.info("key schemas are not using just strings")
            return matches

        if attributes != keys:
            message = (
                "The set of Attributes in AttributeDefinitions: {0} and KeySchemas: {1}"
                " must match at {2}"
            )
            matches.append(
                RuleMatch(
                    path,
                    message.format(
                        sorted(list(attributes)),
                        sorted(list(keys)),
                        "/".join(map(str, path)),
                    ),
                )
            )

        return matches

    def check(self, properties, path, cfn):
        """Check itself"""
        matches = []

        property_sets = cfn.get_object_without_conditions(
            properties,
            [
                "AttributeDefinitions",
                "KeySchema",
                "GlobalSecondaryIndexes",
                "LocalSecondaryIndexes",
                "VectorIndexes",
            ],
        )
        for property_set in property_sets:
            matches.extend(self.check_property_set(property_set, path))
        return matches

    def match_resource_properties(self, properties, _, path, cfn):
        """Match for sub properties"""
        matches = []
        matches.extend(self.check(properties, path, cfn))
        return matches
