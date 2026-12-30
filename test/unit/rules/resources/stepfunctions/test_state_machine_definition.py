"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

from collections import deque

import pytest

from cfnlint.jsonschema.validators import ValidationError
from cfnlint.rules.resources.stepfunctions.StateMachineDefinition import (
    StateMachineDefinition,
)


@pytest.fixture(scope="module")
def rule():
    rule = StateMachineDefinition()
    yield rule


# These state machines for testing have long lines
# with lots of indentation
# ruff: noqa: E501


@pytest.mark.parametrize(
    "name,instance,expected",
    [
        (
            "Valid string json",
            {
                "Definition": {
                    "Comment": (
                        "An example of the Amazon States "
                        "Language for notification on an "
                        "AWS Batch job completion"
                    ),
                    "StartAt": "Submit Batch Job",
                    "TimeoutSeconds": 3600,
                    "States": {
                        "Submit Batch Job": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::batch:submitJob.sync",
                            "Parameters": {
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                        },
                        "Notify Success": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {
                                "Message": (
                                    "Batch job submitted through Step Functions"
                                    " succeeded"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                        "Notify Failure": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {
                                "Message": (
                                    "Batch job submitted through Step Functions failed"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                    },
                }
            },
            [],
        ),
        (
            "Fan out example",
            {
                "Definition": {
                    "Comment": (
                        "An example of the Amazon States Language for fanning out AWS"
                        " Batch job"
                    ),
                    "StartAt": "Generate batch job input",
                    "TimeoutSeconds": 3600,
                    "States": {
                        "Generate batch job input": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::lambda:invoke",
                            "OutputPath": "$.Payload",
                            "Parameters": {
                                "FunctionName": (
                                    "<GENERATE_BATCH_JOB_INPUT_LAMBDA_FUNCTION_NAME>"
                                )
                            },
                            "Next": "Fan out batch jobs",
                        },
                        "Fan out batch jobs": {
                            "Comment": (
                                "Start multiple executions of batch job depending on"
                                " pre-processed data"
                            ),
                            "Type": "Map",
                            "End": True,
                            "ItemsPath": "$",
                            "Parameters": {"BatchNumber.$": "$$.Map.Item.Value"},
                            "ItemProcessor": {
                                "StartAt": "Submit Batch Job",
                                "States": {
                                    "Submit Batch Job": {
                                        "Type": "Task",
                                        "Resource": (
                                            "arn:aws:states:::batch:submitJob.sync"
                                        ),
                                        "Parameters": {
                                            "JobName": "BatchJobFanOut",
                                            "JobQueue": "<BATCH_QUEUE_ARN>",
                                            "JobDefinition": (
                                                "<BATCH_JOB_DEFINITION_ARN>"
                                            ),
                                        },
                                        "End": True,
                                    }
                                },
                            },
                        },
                    },
                }
            },
            [],
        ),
        (
            "Error handling",
            {
                "Definition": (
                    """
                {
                    "Comment": "An example of the Amazon States Language for notification on an AWS Batch job completion",
                    "StartAt": "Submit Batch Job",
                    "TimeoutSeconds": 3600,
                    "States": {
                        "Submit Batch Job": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::batch:submitJob.sync",
                            "Parameters": {
                                "JobName": "BatchJobNotification",
                                "JobQueue": "arn:aws:batch:us-west-2:123456789012:job-queue/BatchJobQueue-123456789abcdef",
                                "JobDefinition": "arn:aws:batch:us-west-2:123456789012:job-definition/BatchJobDefinition-123456789abcdef:1",
                            },
                            "Next": "Notify Success",
                            "Retry": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "IntervalSeconds": 30,
                                    "MaxAttempts": 2,
                                    "BackoffRate": 1.5,
                                }
                            ],
                            "Catch": [
                                {"ErrorEquals": ["States.ALL"], "Next": "Notify Failure"}
                            ],
                        },
                        "Notify Success": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {
                                "Message": "Batch job submitted through Step Functions succeeded",
                                "TopicArn": "arn:aws:sns:us-west-2:123456789012:StepFunctionsSample-BatchJobManagement12345678-9abc-def0-1234-567890abcdef-SNSTopic-A2B3C4D5E6F7G",
                            },
                            "End": True,
                        },
                        "Notify Failure": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {
                                "Message": "Batch job submitted through Step Functions failed",
                                "TopicArn": "arn:aws:sns:us-west-2:123456789012:StepFunctionsSample-BatchJobManagement12345678-9abc-def0-1234-567890abcdef-SNSTopic-A2B3C4D5E6F7G",
                            },
                            "End": True,
                        }
                    }
                }
            """
                )
            },
            [],
        ),
        (
            "Transfer data records",
            {
                "Definition": {
                    "Comment": (
                        "An example of the Amazon States Language for reading messages"
                        " from a DynamoDB table and sending them to SQS"
                    ),
                    "StartAt": "Seed the DynamoDB Table",
                    "TimeoutSeconds": 3600,
                    "States": {
                        "Seed the DynamoDB Table": {
                            "Type": "Task",
                            "Resource": (
                                "arn:aws:lambda:us-east-1:123456789012:function:sqsconnector-SeedingFunction-T3U43VYDU5OQ"
                            ),
                            "ResultPath": "$.List",
                            "Next": "For Loop Condition",
                        },
                        "For Loop Condition": {
                            "Type": "Choice",
                            "Choices": [
                                {
                                    "Not": {
                                        "Variable": "$.List[0]",
                                        "StringEquals": "DONE",
                                    },
                                    "Next": "Read Next Message from DynamoDB",
                                }
                            ],
                            "Default": "Succeed",
                        },
                        "Read Next Message from DynamoDB": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::dynamodb:getItem",
                            "Parameters": {
                                "TableName": "sqsconnector-DDBTable-1CAFOJWP8QD6I",
                                "Key": {"MessageId": {"S.$": "$.List[0]"}},
                            },
                            "ResultPath": "$.DynamoDB",
                            "Next": "Send Message to SQS",
                        },
                        "Send Message to SQS": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sqs:sendMessage",
                            "Parameters": {
                                "MessageBody.$": "$.DynamoDB.Item.Message.S",
                                "QueueUrl": (
                                    "https://sqs.us-east-1.amazonaws.com/123456789012/sqsconnector-SQSQueue-QVGQBW134PWK"
                                ),
                            },
                            "ResultPath": "$.SQS",
                            "Next": "Pop Element from List",
                        },
                        "Pop Element from List": {
                            "Type": "Pass",
                            "Parameters": {"List.$": "$.List[1:]"},
                            "Next": "For Loop Condition",
                        },
                        "Succeed": {"Type": "Succeed"},
                    },
                }
            },
            [],
        ),
        (
            "A map",
            {
                "Definition": {
                    "Comment": (
                        "An example of the Amazon States Language for reading messages"
                        " from an SQS queue and iteratively processing each message."
                    ),
                    "StartAt": "Read messages from SQS Queue",
                    "States": {
                        "Read messages from SQS Queue": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::lambda:invoke",
                            "OutputPath": "$.Payload",
                            "Parameters": {
                                "FunctionName": (
                                    "MapSampleProj-ReadFromSQSQueueLambda-1MY3M63RMJVA9"
                                )
                            },
                            "Next": "Are there messages to process?",
                        },
                        "Are there messages to process?": {
                            "Type": "Choice",
                            "Choices": [
                                {
                                    "Variable": "$",
                                    "StringEquals": "No messages",
                                    "Next": "Finish",
                                }
                            ],
                            "Default": "Process messages",
                        },
                        "Process messages": {
                            "Type": "Map",
                            "Next": "Finish",
                            "ItemsPath": "$",
                            "Parameters": {
                                "MessageNumber.$": "$$.Map.Item.Index",
                                "MessageDetails.$": "$$.Map.Item.Value",
                            },
                            "ItemProcessor": {
                                "StartAt": "Write message to DynamoDB",
                                "States": {
                                    "Write message to DynamoDB": {
                                        "Type": "Task",
                                        "Resource": "arn:aws:states:::dynamodb:putItem",
                                        "ResultPath": None,
                                        "Parameters": {
                                            "TableName": (
                                                "MapSampleProj-DDBTable-YJDJ1MKIN6C5"
                                            ),
                                            "ReturnConsumedCapacity": "TOTAL",
                                            "Item": {
                                                "MessageId": {
                                                    "S.$": "$.MessageDetails.MessageId"
                                                },
                                                "Body": {
                                                    "S.$": "$.MessageDetails.Body"
                                                },
                                            },
                                        },
                                        "Next": "Remove message from SQS queue",
                                    },
                                    "Remove message from SQS queue": {
                                        "Type": "Task",
                                        "Resource": "arn:aws:states:::lambda:invoke",
                                        "InputPath": "$.MessageDetails",
                                        "ResultPath": None,
                                        "Parameters": {
                                            "FunctionName": (
                                                "MapSampleProj-DeleteFromSQSQueueLambda-198J2839ZO5K2"
                                            ),
                                            "Payload": {
                                                "ReceiptHandle.$": "$.ReceiptHandle"
                                            },
                                        },
                                        "Next": "Publish message to SNS topic",
                                    },
                                    "Publish message to SNS topic": {
                                        "Type": "Task",
                                        "Resource": "arn:aws:states:::sns:publish",
                                        "InputPath": "$.MessageDetails",
                                        "Parameters": {
                                            "Subject": "Message from Step Functions!",
                                            "Message.$": "$.Body",
                                            "TopicArn": (
                                                "arn:aws:sns:us-east-1:012345678910:MapSampleProj-SNSTopic-1CQO4HQ3IR1KN"
                                            ),
                                        },
                                        "End": True,
                                    },
                                },
                            },
                        },
                        "Finish": {"Type": "Succeed"},
                    },
                }
            },
            [],
        ),
        (
            "Test functions",
            {
                "Definition": {
                    "StartAt": "Task1",
                    "States": {
                        "Task1": {
                            "Type": "Task",
                            "Credentials": {
                                "Data": "input data",
                                "Algorithm": "SHA-1",
                            },
                            "Resource": "arn:aws:states:::batch:submitJob.sync",
                            "End": True,
                        },
                    },
                }
            },
            [],
        ),
        (
            "Choices",
            {
                "Definition": {
                    "StartAt": "ChoiceStateX",
                    "States": {
                        "ChoiceStateX": {
                            "Type": "Choice",
                            "Choices": [
                                {
                                    "Not": {
                                        "Variable": "$.type",
                                        "StringEquals": "Private",
                                    },
                                    "Next": "Public",
                                },
                                {
                                    "Variable": "$.value",
                                    "NumericEquals": 0,
                                    "Next": "ValueIsZero",
                                },
                                {
                                    "And": [
                                        {
                                            "Variable": "$.value",
                                            "NumericGreaterThanEquals": 20,
                                        },
                                        {"Variable": "$.value", "NumericLessThan": 30},
                                    ],
                                    "Next": "ValueInTwenties",
                                },
                                {
                                    "Variable": "$.value",
                                    "NumericLessThan": 0,
                                    "Next": "ValueIsNegative",
                                },
                            ],
                            "Default": "DefaultState",
                        },
                        "Public": {
                            "Type": "Task",
                            "Resource": (
                                "arn:aws:lambda:us-east-1:123456789012:function:Foo"
                            ),
                            "Next": "NextState",
                        },
                        "ValueIsZero": {
                            "Type": "Task",
                            "Resource": (
                                "arn:aws:lambda:us-east-1:123456789012:function:Zero"
                            ),
                            "Next": "NextState",
                        },
                        "ValueInTwenties": {
                            "Type": "Task",
                            "Resource": (
                                "arn:aws:lambda:us-east-1:123456789012:function:Bar"
                            ),
                            "Next": "NextState",
                        },
                        "ValueIsNegative": {
                            "Type": "Succeed",
                        },
                        "DefaultState": {"Type": "Fail", "Cause": "No Matches!"},
                    },
                }
            },
            [],
        ),
        (
            "Invalid configuration",
            {
                "Definition": {
                    "StartAt": "SampleChoice",
                    "States": {
                        "NoType": {},
                        "SampleChoice": {
                            "Default": "__SucceedEntryPoint__",
                            "Type": "Choice",
                        },
                        "__SucceedEntryPoint__": {"Type": "Pass"},
                    },
                }
            },
            [
                ValidationError(
                    "'Type' is a required property",
                    rule=StateMachineDefinition(),
                    validator="required",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "required",
                        ]
                    ),
                    path=deque(["Definition", "States", "NoType"]),
                ),
                ValidationError(
                    "'Choices' is a required property",
                    rule=StateMachineDefinition(),
                    validator="required",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            0,
                            "then",
                            "required",
                        ]
                    ),
                    path=deque(["Definition", "States", "SampleChoice"]),
                ),
                ValidationError(
                    "Only one of ['Next', 'End'] is a required property",
                    rule=StateMachineDefinition(),
                    validator="requiredXor",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            3,
                            "then",
                            "requiredXor",
                        ]
                    ),
                    path=deque(["Definition", "States", "__SucceedEntryPoint__"]),
                ),
            ],
        ),
        (
            "Invalid string definition",
            {
                "Definition": (
                    """
                    {
                        "States": {
                            "NoType": {}
                        }
                    }
                """
                )
            },
            [
                ValidationError(
                    "'Type' is a required property at 'States/NoType'",
                    rule=StateMachineDefinition(),
                    validator="required",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "required",
                        ]
                    ),
                    path=deque(["Definition", "States", "NoType"]),
                ),
                ValidationError(
                    "'StartAt' is a required property",
                    rule=StateMachineDefinition(),
                    validator="required",
                    schema_path=deque(
                        [
                            "required",
                        ]
                    ),
                    path=deque(["Definition"]),
                ),
            ],
        ),
        (
            "Valid string json with definition substitution",
            {
                "DefinitionSubstitutions": {"jobqueue": {"Ref": "MyJob"}},
                "Definition": {
                    "Comment": (
                        "An example of the Amazon States "
                        "Language for notification on an "
                        "AWS Batch job completion"
                    ),
                    "StartAt": "Submit Batch Job",
                    "TimeoutSeconds": 3600,
                    "States": {
                        "Submit Batch Job": {
                            "Type": "Task",
                            "Resource": "${jobqueue}",
                            "Parameters": {
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                        },
                        "Notify Success": {
                            "Type": "Task",
                            "Resource": "${invalid}",
                            "Parameters": {
                                "Message": (
                                    "Batch job submitted through Step Functions"
                                    " succeeded"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                        "Notify Failure": {
                            "Type": "Task",
                            "Resource": [],
                            "Parameters": {
                                "Message": (
                                    "Batch job submitted through Step Functions failed"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                    },
                },
            },
            [
                ValidationError(
                    "'${invalid}' does not match "
                    "'^arn:aws[A-Za-z\\\\-]*?:([a-z]|-)+:([a-z]|[0-9]|-)*:[0-9]*:([a-z]|-)+:[a-zA-Z0-9-_.]+(:(\\\\$LATEST|[a-zA-Z0-9-_\\\\.]+))?$'",
                    rule=StateMachineDefinition(),
                    validator="pattern",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "properties",
                            "Resource",
                            "pattern",
                        ]
                    ),
                    path=deque(["Definition", "States", "Notify Success", "Resource"]),
                ),
                ValidationError(
                    "[] is not of type 'string'",
                    rule=StateMachineDefinition(),
                    validator="type",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "properties",
                            "Resource",
                            "type",
                        ]
                    ),
                    path=deque(["Definition", "States", "Notify Failure", "Resource"]),
                ),
            ],
        ),
        (
            "Valid string json",
            {
                "DefinitionSubstitutions": "jobqueue",
                "Definition": {
                    "Comment": (
                        "An example of the Amazon States "
                        "Language for notification on an "
                        "AWS Batch job completion"
                    ),
                    "StartAt": "Submit Batch Job",
                    "TimeoutSeconds": 3600,
                    "States": {
                        "Submit Batch Job": {
                            "Type": "Task",
                            "Resource": "${jobqueue}",
                            "Parameters": {
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                        },
                        "Notify Success": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {
                                "Message": (
                                    "Batch job submitted through Step Functions"
                                    " succeeded"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                        "Notify Failure": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {
                                "Message": (
                                    "Batch job submitted through Step Functions failed"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                    },
                },
            },
            [
                ValidationError(
                    "'${jobqueue}' does not match "
                    "'^arn:aws[A-Za-z\\\\-]*?:([a-z]|-)+:([a-z]|[0-9]|-)*:[0-9]*:([a-z]|-)+:[a-zA-Z0-9-_.]+(:(\\\\$LATEST|[a-zA-Z0-9-_\\\\.]+))?$'",
                    rule=StateMachineDefinition(),
                    validator="pattern",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "properties",
                            "Resource",
                            "pattern",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Submit Batch Job", "Resource"]
                    ),
                ),
            ],
        ),
        (
            "Using a function",
            {"Definition": {"Fn::Join": ["\n", []]}},
            [],
        ),
        (
            "Invalid query languages",
            {
                "DefinitionSubstitutions": {"jobqueue": {"Ref": "MyJob"}},
                "Definition": {
                    "Comment": (
                        "An example of the Amazon States "
                        "Language for notification on an "
                        "AWS Batch job completion"
                    ),
                    "StartAt": "Submit Batch Job 1",
                    "TimeoutSeconds": 3600,
                    "States": {
                        "Submit Batch Job 1": {
                            "Type": "Task",
                            "Resource": "${jobqueue}",
                            "Parameters": {  # fails because JSONata doesn't support Parameters
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                            "QueryLanguage": "JSONata",
                        },
                        "Submit Batch Job 2": {
                            "Type": "Task",
                            "Resource": "${jobqueue}",
                            "Arguments": {  # fails because JSONPath doesn't support Arguments
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                            "QueryLanguage": "JSONPath",
                        },
                        "Submit Batch Job 3": {
                            "Type": "Task",
                            "Resource": "${jobqueue}",
                            "Arguments": {  # fails because JSONPath is the default for Query Language
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                        },
                        "Choices1": {
                            "Type": "Choice",
                            "Choices": [
                                {
                                    "Condition": "BatchJobNotification",
                                    "Next": "Notify Success",
                                }
                            ],
                            "Next": "Notify Success",
                            "QueryLanguage": "JSONata",
                        },
                        "Choices2": {
                            "Type": "Choice",
                            "Choices": [
                                {
                                    "Condition": "BatchJobNotification",
                                    "Next": "Notify Success",
                                },
                                {
                                    "Variable": "$.value",
                                    "NumericLessThan": 0,
                                    # missing next
                                },
                            ],
                            "Next": "Notify Success",
                        },
                        "Choices3": {
                            "Type": "Choice",
                            "Choices": [
                                {
                                    "And": "BatchJobNotification",
                                    "Next": "Notify Success",
                                }
                            ],
                            "Next": "Notify Success",
                            "QueryLanguage": "JSONata",
                        },
                        "Notify Success": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {
                                "Message": (
                                    "Batch job submitted through Step Functions"
                                    " succeeded"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                        "Notify Failure": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {
                                "Message": (
                                    "Batch job submitted through Step Functions failed"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                    },
                },
            },
            [
                ValidationError(
                    "Additional properties are not allowed ('Parameters' was"
                    " unexpected)",
                    rule=StateMachineDefinition(),
                    validator=None,
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            13,
                            "then",
                            "allOf",
                            0,
                            "then",
                            "properties",
                            "Parameters",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Submit Batch Job 1", "Parameters"]
                    ),
                ),
                ValidationError(
                    "Additional properties are not allowed ('Arguments' was"
                    " unexpected)",
                    rule=StateMachineDefinition(),
                    validator=None,
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "allOf",
                            1,
                            "then",
                            "properties",
                            "Arguments",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Submit Batch Job 2", "Arguments"]
                    ),
                ),
                ValidationError(
                    "Additional properties are not allowed ('Arguments' was"
                    " unexpected)",
                    rule=StateMachineDefinition(),
                    validator=None,
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "allOf",
                            1,
                            "then",
                            "properties",
                            "Arguments",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Submit Batch Job 3", "Arguments"]
                    ),
                ),
                ValidationError(
                    "Only one of ['And', 'BooleanEquals', 'BooleanEqualsPath',"
                    " 'IsBoolean', 'IsNull', 'IsNumeric', 'IsPresent', 'IsString',"
                    " 'IsTimestamp', 'Not', 'NumericEquals', 'NumericEqualsPath',"
                    " 'NumericGreaterThan', 'NumericGreaterThanPath',"
                    " 'NumericGreaterThanEquals', 'NumericGreaterThanEqualsPath',"
                    " 'NumericLessThan', 'NumericLessThanPath',"
                    " 'NumericLessThanEquals', 'NumericLessThanEqualsPath', 'Or',"
                    " 'StringEquals', 'StringEqualsPath', 'StringGreaterThan',"
                    " 'StringGreaterThanPath', 'StringGreaterThanEquals',"
                    " 'StringGreaterThanEqualsPath', 'StringLessThan',"
                    " 'StringLessThanPath', 'StringLessThanEquals',"
                    " 'StringLessThanEqualsPath', 'StringMatches', 'TimestampEquals',"
                    " 'TimestampEqualsPath', 'TimestampGreaterThan',"
                    " 'TimestampGreaterThanPath', 'TimestampGreaterThanEquals',"
                    " 'TimestampGreaterThanEqualsPath', 'TimestampLessThan',"
                    " 'TimestampLessThanPath', 'TimestampLessThanEquals',"
                    " 'TimestampLessThanEqualsPath'] is a required property",
                    rule=StateMachineDefinition(),
                    validator="requiredXor",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            0,
                            "then",
                            "allOf",
                            1,
                            "then",
                            "properties",
                            "Choices",
                            "items",
                            "requiredXor",
                        ]
                    ),
                    path=deque(["Definition", "States", "Choices2", "Choices", 0]),
                ),
                ValidationError(
                    "'Next' is a required property",
                    rule=StateMachineDefinition(),
                    validator="required",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            0,
                            "then",
                            "allOf",
                            1,
                            "then",
                            "properties",
                            "Choices",
                            "items",
                            "required",
                        ]
                    ),
                    path=deque(["Definition", "States", "Choices2", "Choices", 1]),
                ),
                ValidationError(
                    "'Condition' is a required property",
                    rule=StateMachineDefinition(),
                    validator="required",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            8,
                            "then",
                            "allOf",
                            0,
                            "properties",
                            "Choices",
                            "items",
                            "required",
                        ]
                    ),
                    path=deque(["Definition", "States", "Choices3", "Choices", 0]),
                ),
                ValidationError(
                    "Additional properties are not allowed ('And' was unexpected)",
                    rule=StateMachineDefinition(),
                    validator="additionalProperties",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            8,
                            "then",
                            "allOf",
                            0,
                            "properties",
                            "Choices",
                            "items",
                            "additionalProperties",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Choices3", "Choices", 0, "And"]
                    ),
                ),
            ],
        ),
        (
            "JSONAta set at the top level",
            {
                "DefinitionSubstitutions": {"jobqueue": {"Ref": "MyJob"}},
                "Definition": {
                    "Comment": (
                        "An example of the Amazon States "
                        "Language for notification on an "
                        "AWS Batch job completion"
                    ),
                    "StartAt": "Submit Batch Job 1",
                    "TimeoutSeconds": 3600,
                    "QueryLanguage": "JSONata",
                    "States": {
                        "Submit Batch Job 1": {
                            "Type": "Task",
                            "Resource": "${jobqueue}",
                            "QueryLanguage": (
                                "JSONPath"
                            ),  # fails because QueryLanguage for JSONata can't be over written
                            "Parameters": {  # fails because JSONata doesn't support Parameters
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                        },
                        "Submit Batch Job 2": {
                            "Type": "Task",
                            "Resource": "${jobqueue}",
                            "Arguments": {
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                            "QueryLanguage": "JSONata",
                        },
                        "Submit Batch Job 3": {
                            "Type": "Task",
                            "Resource": "${jobqueue}",
                            "Arguments": {
                                "JobName": "BatchJobNotification",
                                "JobQueue": (
                                    "arn:aws:batch:us-east-1:123456789012:job-queue/BatchJobQueue-7049d367474b4dd"
                                ),
                                "JobDefinition": (
                                    "arn:aws:batch:us-east-1:123456789012:job-definition/BatchJobDefinition-74d55ec34c4643c:1"
                                ),
                            },
                            "Next": "Notify Success",
                            "Catch": [
                                {
                                    "ErrorEquals": ["States.ALL"],
                                    "Next": "Notify Failure",
                                }
                            ],
                        },
                        "Notify Success": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {  # fails because the default is now JSONata
                                "Message": (
                                    "Batch job submitted through Step Functions"
                                    " succeeded"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                        "Choices1": {
                            "Type": "Choice",
                            "Choices": [
                                {
                                    "Condition": (
                                        "{% $states.input.type != 'Private' %}"
                                    ),
                                    "Next": "Notify Failure",
                                },
                            ],
                            "End": True,
                        },
                        "Choices2": {
                            "Type": "Choice",
                            "Choices": [
                                {
                                    "And": "{% $states.input.type != 'Private' %}",
                                    "Next": "Notify Failure",
                                },
                            ],
                            "End": True,
                        },
                        "Notify Failure": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::sns:publish",
                            "Parameters": {  # fails because the default is now JSONata
                                "Message": (
                                    "Batch job submitted through Step Functions failed"
                                ),
                                "TopicArn": (
                                    "arn:aws:sns:us-east-1:123456789012:batchjobnotificatiointemplate-SNSTopic-1J757CVBQ2KHM"
                                ),
                            },
                            "End": True,
                        },
                    },
                },
            },
            [
                ValidationError(
                    "'JSONata' was expected",
                    rule=StateMachineDefinition(),
                    validator="const",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "allOf",
                            0,
                            "properties",
                            "QueryLanguage",
                            "const",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Submit Batch Job 1", "QueryLanguage"]
                    ),
                ),
                ValidationError(
                    "Additional properties are not allowed ('Parameters' was"
                    " unexpected)",
                    rule=StateMachineDefinition(),
                    validator=None,
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "allOf",
                            0,
                            "properties",
                            "Parameters",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Submit Batch Job 1", "Parameters"]
                    ),
                ),
                ValidationError(
                    "Additional properties are not allowed ('Parameters' was"
                    " unexpected)",
                    rule=StateMachineDefinition(),
                    validator=None,
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "allOf",
                            0,
                            "properties",
                            "Parameters",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Notify Success", "Parameters"]
                    ),
                ),
                ValidationError(
                    "'Condition' is a required property",
                    rule=StateMachineDefinition(),
                    validator="required",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            0,
                            "then",
                            "allOf",
                            0,
                            "properties",
                            "Choices",
                            "items",
                            "required",
                        ]
                    ),
                    path=deque(["Definition", "States", "Choices2", "Choices", 0]),
                ),
                ValidationError(
                    "Additional properties are not allowed ('And' was unexpected)",
                    rule=StateMachineDefinition(),
                    validator="additionalProperties",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            0,
                            "then",
                            "allOf",
                            0,
                            "properties",
                            "Choices",
                            "items",
                            "additionalProperties",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Choices2", "Choices", 0, "And"]
                    ),
                ),
                ValidationError(
                    "Additional properties are not allowed ('Parameters' was"
                    " unexpected)",
                    rule=StateMachineDefinition(),
                    validator=None,
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "allOf",
                            0,
                            "properties",
                            "Parameters",
                        ]
                    ),
                    path=deque(
                        ["Definition", "States", "Notify Failure", "Parameters"]
                    ),
                ),
            ],
        ),
        (
            "Missing StartAt target",
            {
                "Definition": {
                    "StartAt": "FAIL",
                    "States": {
                        "Pass": {
                            "Type": "Pass",
                            "Next": "Success",
                        },
                        "Success": {
                            "Type": "Succeed",
                        },
                    },
                }
            },
            [
                ValidationError(
                    "Missing 'Next' target 'FAIL' at /StartAt",
                    rule=StateMachineDefinition(),
                    path=deque(["Definition", "StartAt"]),
                ),
            ],
        ),
        (
            "Parallel state with missing StartAt target",
            {
                "Definition": {
                    "StartAt": "ParallelState",
                    "States": {
                        "ParallelState": {
                            "Type": "Parallel",
                            "Branches": [
                                {
                                    "StartAt": "FAIL",
                                    "States": {
                                        "BranchState": {
                                            "Type": "Pass",
                                            "End": True,
                                        },
                                    },
                                }
                            ],
                            "End": True,
                        },
                    },
                }
            },
            [
                ValidationError(
                    "Missing 'Next' target 'FAIL' at /States/ParallelState/Branches/0/StartAt",
                    rule=StateMachineDefinition(),
                    path=deque(
                        [
                            "Definition",
                            "States",
                            "ParallelState",
                            "Branches",
                            0,
                            "StartAt",
                        ]
                    ),
                ),
            ],
        ),
        (
            "Parallel state with Map/ItemProcessor missing StartAt target",
            {
                "Definition": {
                    "StartAt": "ParallelExecution",
                    "States": {
                        "ParallelExecution": {
                            "Type": "Parallel",
                            "Branches": [
                                {
                                    "StartAt": "Pass1",
                                    "States": {"Pass1": {"Type": "Pass", "End": True}},
                                },
                                {
                                    "StartAt": "TestMap",
                                    "States": {
                                        "TestMap": {
                                            "Type": "Map",
                                            "ItemsPath": "$",
                                            "ItemProcessor": {
                                                "ProcessorConfig": {"Mode": "INLINE"},
                                                "StartAt": "FAIL",
                                                "States": {
                                                    "Pass2": {
                                                        "Type": "Pass",
                                                        "End": True,
                                                    }
                                                },
                                            },
                                            "End": True,
                                        }
                                    },
                                },
                            ],
                            "End": True,
                        }
                    },
                }
            },
            [
                ValidationError(
                    "Missing 'Next' target 'FAIL' at /States/ParallelExecution/Branches/1/States/TestMap/ItemProcessor/StartAt",
                    rule=StateMachineDefinition(),
                    path=deque(
                        [
                            "Definition",
                            "States",
                            "ParallelExecution",
                            "Branches",
                            1,
                            "States",
                            "TestMap",
                            "ItemProcessor",
                            "StartAt",
                        ]
                    ),
                ),
            ],
        ),
        (
            "Map state with missing StartAt target in ItemProcessor",
            {
                "Definition": {
                    "StartAt": "MapState",
                    "States": {
                        "MapState": {
                            "Type": "Map",
                            "ItemProcessor": {
                                "StartAt": "FAIL",
                                "States": {
                                    "ProcessItem": {
                                        "Type": "Pass",
                                        "End": True,
                                    },
                                },
                            },
                            "End": True,
                        },
                    },
                }
            },
            [
                ValidationError(
                    "Missing 'Next' target 'FAIL' at /States/MapState/ItemProcessor/StartAt",
                    rule=StateMachineDefinition(),
                    path=deque(
                        ["Definition", "States", "MapState", "ItemProcessor", "StartAt"]
                    ),
                ),
            ],
        ),
        (
            "Map state with missing StartAt target in Iterator",
            {
                "Definition": {
                    "StartAt": "MapState",
                    "States": {
                        "MapState": {
                            "Type": "Map",
                            "Iterator": {
                                "StartAt": "FAIL",
                                "States": {
                                    "ProcessItem": {
                                        "Type": "Pass",
                                        "End": True,
                                    },
                                },
                            },
                            "End": True,
                        },
                    },
                }
            },
            [
                ValidationError(
                    "Missing 'Next' target 'FAIL' at /States/MapState/Iterator/StartAt",
                    rule=StateMachineDefinition(),
                    path=deque(
                        ["Definition", "States", "MapState", "Iterator", "StartAt"]
                    ),
                ),
            ],
        ),
        (
            "JSONata string Arguments in task",
            {
                "Definition": {
                    "QueryLanguage": "JSONata",
                    "StartAt": "MyTask",
                    "States": {
                        "MyTask": {
                            "Type": "Task",
                            "Resource": "arn:aws:states:::aws-sdk:s3:listObjectsV2",
                            "Arguments": '{% $merge([{"Bucket": "my-bucket"}]) %}',
                            "End": True,
                        },
                    },
                }
            },
            [],
        ),
        (
            "Task resource ARNs from other partitions",
            {
                "Definition": {
                    "StartAt": "China",
                    "States": {
                        "China": {
                            "Type": "Task",
                            "Resource": "arn:aws-cn:lambda:cn-north-1:123456789012:function:worker",
                            "Next": "Eusc",
                        },
                        "Eusc": {
                            "Type": "Task",
                            "Resource": "arn:aws-eusc:lambda:eusc-de-east-1:123456789012:function:worker:$LATEST",
                            "End": True,
                        },
                    },
                }
            },
            [],
        ),
        (
            "Task resource ARN from an unknown partition",
            {
                "Definition": {
                    "StartAt": "Other",
                    "States": {
                        "Other": {
                            "Type": "Task",
                            "Resource": "arn:azure:lambda:us-east-1:123456789012:function:worker",
                            "End": True,
                        },
                    },
                }
            },
            [
                ValidationError(
                    (
                        "'arn:azure:lambda:us-east-1:123456789012:function:worker' "
                        "does not match '^arn:aws[A-Za-z\\\\-]*?:([a-z]|-)+:([a-z]|[0-9]|-)*:[0-9]*:([a-z]|-)+:[a-zA-Z0-9-_.]+(:(\\\\$LATEST|[a-zA-Z0-9-_\\\\.]+))?$'"
                    ),
                    rule=StateMachineDefinition(),
                    validator="pattern",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "properties",
                            "Resource",
                            "pattern",
                        ]
                    ),
                    path=deque(["Definition", "States", "Other", "Resource"]),
                ),
            ],
        ),
        (
            "Placeholder inside a longer string is substituted",
            {
                "DefinitionSubstitutions": {"Partition": {"Ref": "AWS::Partition"}},
                "Definition": {
                    "StartAt": "Invoke",
                    "States": {
                        "Invoke": {
                            "Type": "Task",
                            "Resource": "arn:${Partition}:states:::lambda:invoke",
                            "End": True,
                        }
                    },
                },
            },
            [],
        ),
        (
            "StartAt exists in all Fn::If States branches",
            {
                "Definition": {
                    "StartAt": "Echo",
                    "States": {
                        "Fn::If": [
                            "DoDechunk",
                            {
                                "Echo": {
                                    "Type": "Pass",
                                    "Next": "Dechunk",
                                },
                                "Dechunk": {"Type": "Pass", "End": True},
                            },
                            {
                                "Echo": {"Type": "Pass", "End": True},
                            },
                        ]
                    },
                }
            },
            [],
        ),
        (
            "Placeholder inside a longer string is not declared",
            {
                "DefinitionSubstitutions": {"Partition": {"Ref": "AWS::Partition"}},
                "Definition": {
                    "StartAt": "Invoke",
                    "States": {
                        "Invoke": {
                            "Type": "Task",
                            "Resource": "arn:${Other}:states:::lambda:invoke",
                            "End": True,
                        }
                    },
                },
            },
            [
                ValidationError(
                    "'arn:${Other}:states:::lambda:invoke' does not match "
                    "'^arn:aws[A-Za-z\\\\-]*?:([a-z]|-)+:([a-z]|[0-9]|-)*:[0-9]*:([a-z]|-)+:[a-zA-Z0-9-_.]+(:(\\\\$LATEST|[a-zA-Z0-9-_\\\\.]+))?$'",
                    rule=StateMachineDefinition(),
                    validator="pattern",
                    schema_path=deque(
                        [
                            "properties",
                            "States",
                            "patternProperties",
                            "^.{1,80}$",
                            "allOf",
                            5,
                            "then",
                            "properties",
                            "Resource",
                            "pattern",
                        ]
                    ),
                    path=deque(["Definition", "States", "Invoke", "Resource"]),
                ),
            ],
        ),
        (
            "StartAt missing from one Fn::If States branch",
            {
                "Definition": {
                    "StartAt": "Echo",
                    "States": {
                        "Fn::If": [
                            "DoDechunk",
                            {
                                "Echo": {
                                    "Type": "Pass",
                                    "Next": "Dechunk",
                                },
                                "Dechunk": {"Type": "Pass", "End": True},
                            },
                            {
                                "Other": {"Type": "Pass", "End": True},
                            },
                        ]
                    },
                }
            },
            [
                ValidationError(
                    "Missing 'Next' target 'Echo' at /StartAt",
                    rule=StateMachineDefinition(),
                    path=deque(["Definition", "StartAt"]),
                ),
            ],
        ),
        (
            "StartAt missing from all Fn::If States branches",
            {
                "Definition": {
                    "StartAt": "Echo",
                    "States": {
                        "Fn::If": [
                            "DoDechunk",
                            {
                                "Other": {"Type": "Pass", "End": True},
                            },
                            {
                                "Another": {"Type": "Pass", "End": True},
                            },
                        ]
                    },
                }
            },
            [
                ValidationError(
                    "Missing 'Next' target 'Echo' at /StartAt",
                    rule=StateMachineDefinition(),
                    path=deque(["Definition", "StartAt"]),
                ),
            ],
        ),
        (
            "Nested StartAt inside an Fn::If States branch",
            {
                "Definition": {
                    "StartAt": "Work",
                    "States": {
                        "Fn::If": [
                            "DoDechunk",
                            {
                                "Work": {
                                    "Type": "Parallel",
                                    "Branches": [
                                        {
                                            "StartAt": "Missing",
                                            "States": {
                                                "Done": {
                                                    "Type": "Pass",
                                                    "End": True,
                                                },
                                            },
                                        },
                                    ],
                                    "End": True,
                                },
                            },
                            {
                                "Work": {"Type": "Pass", "End": True},
                            },
                        ]
                    },
                }
            },
            [
                ValidationError(
                    "Missing 'Next' target 'Missing' "
                    "at /States/Work/Branches/0/StartAt",
                    rule=StateMachineDefinition(),
                    path=deque(
                        [
                            "Definition",
                            "States",
                            "Work",
                            "Branches",
                            0,
                            "StartAt",
                        ]
                    ),
                ),
            ],
        ),
        (
            "States is a Ref so StartAt is not validated",
            {
                "Definition": {
                    "StartAt": "Echo",
                    "States": {"Ref": "MyStates"},
                }
            },
            [],
        ),
    ],
)
def test_validate(
    name,
    instance,
    expected,
    rule,
    validator,
):
    errs = list(rule.validate(validator, {}, instance, {}))
    assert errs == expected, f"{name!r} test failed with {errs!r}"


def test_fix_message_with_array_index_in_path(rule, validator):
    # Regression test for https://github.com/aws-cloudformation/cfn-lint/issues/4775
    # An error inside a JSON-string DefinitionString whose path crosses an
    # array (here Catch[0]) must not raise TypeError while appending the
    # path to the message, and no finding may be swallowed.
    instance = {
        "DefinitionString": (
            '{"StartAt": "Missing", '
            '"States": {'
            '  "T": {"Type": "Task", '
            '        "Resource": "arn:aws:states:::lambda:invoke", '
            '        "Catch": [{"ErrorEquals": "States.ALL", "Next": "Done"}], '
            '        "End": true}, '
            '  "Done": {"Type": "Sleep", "End": true}}}'
        )
    }
    errs = list(rule.validate(validator, {}, instance, {}))
    messages = [e.message for e in errs]
    assert any(
        "at 'States/T/Catch/0/ErrorEquals'" in message for message in messages
    ), f"array-path E3601 finding missing: {messages!r}"
    assert any("Missing 'Next' target 'Missing'" in message for message in messages)
    assert any("'Sleep' is not one of" in message for message in messages)
    assert not any("sequence item" in message for message in messages), (
        f"E1101 crash surfaced: {messages!r}"
    )


def _state(state, next_state=None, **properties):
    state = {**state, **properties}
    if next_state:
        state["Next"] = next_state
    else:
        state["End"] = True
    return state


_TASK = {
    "Type": "Task",
    "Resource": "arn:aws:states:::lambda:invoke",
    "Arguments": {"FunctionName": "arn:aws:lambda:us-east-1:123456789012:function:f"},
}

_INLINE_MAP = {
    "Type": "Map",
    "Items": "{% $states.input.items %}",
    "ItemProcessor": {
        "StartAt": "P",
        "States": {"P": {"Type": "Pass", "End": True}},
    },
}

_DISTRIBUTED_MAP = {
    **_INLINE_MAP,
    "ItemProcessor": {
        "ProcessorConfig": {"Mode": "DISTRIBUTED", "ExecutionType": "STANDARD"},
        "StartAt": "P",
        "States": {"P": {"Type": "Pass", "End": True}},
    },
}


@pytest.mark.parametrize(
    "name,definition,expected",
    [
        (
            "JSONata set on states under a JSONPath state machine",
            # https://github.com/aws-cloudformation/cfn-lint/issues/4881
            {
                "StartAt": "Task",
                "States": {
                    "Task": _state(
                        _TASK,
                        "Wait",
                        QueryLanguage="JSONata",
                        Arguments="{% $states.input %}",
                        TimeoutSeconds="{% $states.input.timeout %}",
                    ),
                    "Wait": _state(
                        {"Type": "Wait"},
                        "Map",
                        QueryLanguage="JSONata",
                        Seconds="{% $states.input.seconds %}",
                    ),
                    "Map": _state(
                        _INLINE_MAP,
                        "Done",
                        QueryLanguage="JSONata",
                        ItemSelector="{% $states.context.Map.Item.Value %}",
                    ),
                    "Done": {
                        "Type": "Succeed",
                        "QueryLanguage": "JSONata",
                        "Output": "{% $states.input %}",
                    },
                },
            },
            [],
        ),
        (
            "JSONata expressions in numeric fields",
            {
                "QueryLanguage": "JSONata",
                "StartAt": "Task",
                "States": {
                    "Task": _state(
                        _TASK,
                        "Map",
                        TimeoutSeconds="{% $states.input.timeout %}",
                        HeartbeatSeconds="{% $states.input.heartbeat %}",
                    ),
                    "Map": _state(
                        _DISTRIBUTED_MAP,
                        MaxConcurrency="{% $states.input.concurrency %}",
                        ToleratedFailureCount="{% $states.input.count %}",
                        ToleratedFailurePercentage="{% $states.input.percent %}",
                        ItemSelector="{% $states.context.Map.Item.Value %}",
                    ),
                },
            },
            [],
        ),
        (
            "JSONata numeric fields keep their limits",
            {
                "QueryLanguage": "JSONata",
                "StartAt": "Task",
                "States": {"Task": _state(_TASK, TimeoutSeconds=0)},
            },
            [
                (
                    "0 is less than the minimum of 1",
                    ["Definition", "States", "Task", "TimeoutSeconds"],
                ),
            ],
        ),
        (
            "JSONata numeric fields accept the boundary value",
            {
                "QueryLanguage": "JSONata",
                "StartAt": "Task",
                "States": {"Task": _state(_TASK, TimeoutSeconds=1)},
            },
            [],
        ),
        (
            "Unresolvable numeric fields are silent",
            {
                "QueryLanguage": "JSONata",
                "StartAt": "Task",
                "States": {
                    "Task": _state(_TASK, TimeoutSeconds={"Ref": "Timeout"}),
                },
            },
            [],
        ),
        (
            "Unresolvable QueryLanguage on a state skips the state",
            # The route for every state type depends on QueryLanguage, so a
            # value cfn-lint cannot resolve leaves the state unchecked.
            # Bogus is invalid in both languages and proves nothing fires.
            {
                "StartAt": "Task",
                "States": {
                    "Task": _state(
                        _TASK,
                        QueryLanguage={"Ref": "QueryLanguage"},
                        Arguments="{% $states.input %}",
                        Bogus=1,
                    ),
                },
            },
            [],
        ),
        (
            "Conditional QueryLanguage on a state is checked for each value",
            {
                "StartAt": "Task",
                "States": {
                    "Task": _state(
                        {"Type": "Task", "Resource": _TASK["Resource"]},
                        QueryLanguage={"Fn::If": ["IsJSONata", "JSONata", "JSONPath"]},
                        Parameters={},
                        Output={},
                    ),
                },
            },
            [
                (
                    "Additional properties are not allowed ('Output' was unexpected)",
                    ["Definition", "States", "Task", "Output"],
                ),
                (
                    "Additional properties are not allowed ('Parameters' was unexpected)",
                    ["Definition", "States", "Task", "Parameters"],
                ),
            ],
        ),
        (
            "Path fields are not allowed with JSONata",
            {
                "QueryLanguage": "JSONata",
                "StartAt": "Task",
                "States": {
                    "Task": _state(
                        _TASK,
                        "Wait",
                        HeartbeatSecondsPath="$.heartbeat",
                        TimeoutSecondsPath="$.timeout",
                    ),
                    "Wait": _state(
                        {"Type": "Wait"},
                        "Map",
                        SecondsPath="$.seconds",
                        TimestampPath="$.timestamp",
                    ),
                    "Map": _state(
                        _DISTRIBUTED_MAP,
                        MaxConcurrencyPath="$.concurrency",
                        ToleratedFailureCountPath="$.count",
                        ToleratedFailurePercentagePath="$.percent",
                    ),
                },
            },
            [
                (
                    "Additional properties are not allowed ('HeartbeatSecondsPath' was unexpected)",
                    ["Definition", "States", "Task", "HeartbeatSecondsPath"],
                ),
                (
                    "Additional properties are not allowed ('TimeoutSecondsPath' was unexpected)",
                    ["Definition", "States", "Task", "TimeoutSecondsPath"],
                ),
                (
                    "Additional properties are not allowed ('SecondsPath' was unexpected)",
                    ["Definition", "States", "Wait", "SecondsPath"],
                ),
                (
                    "Additional properties are not allowed ('TimestampPath' was unexpected)",
                    ["Definition", "States", "Wait", "TimestampPath"],
                ),
                (
                    "Additional properties are not allowed ('MaxConcurrencyPath' was unexpected)",
                    ["Definition", "States", "Map", "MaxConcurrencyPath"],
                ),
                (
                    "Additional properties are not allowed ('ToleratedFailureCountPath' was unexpected)",
                    ["Definition", "States", "Map", "ToleratedFailureCountPath"],
                ),
                (
                    "Additional properties are not allowed ('ToleratedFailurePercentagePath' was unexpected)",
                    ["Definition", "States", "Map", "ToleratedFailurePercentagePath"],
                ),
            ],
        ),
        (
            "Child states do not inherit QueryLanguage from a parent state",
            {
                "StartAt": "Map",
                "States": {
                    "Map": _state(
                        _INLINE_MAP,
                        QueryLanguage="JSONata",
                        ItemProcessor={
                            "StartAt": "Child",
                            "States": {
                                "Child": _state(
                                    {"Type": "Pass"},
                                    InputPath="$",
                                    Output="{% $states.input %}",
                                )
                            },
                        },
                    ),
                },
            },
            [
                (
                    "Additional properties are not allowed ('Output' was unexpected)",
                    [
                        "Definition",
                        "States",
                        "Map",
                        "ItemProcessor",
                        "States",
                        "Child",
                        "Output",
                    ],
                ),
            ],
        ),
        (
            "Succeed state fields follow the query language",
            {
                "StartAt": "JSONPath",
                "States": {
                    "JSONPath": {
                        "Type": "Succeed",
                        "InputPath": "$.input",
                        "OutputPath": "$.output",
                        "Output": {"a": 1},
                    },
                    "JSONata": {
                        "Type": "Succeed",
                        "QueryLanguage": "JSONata",
                        "InputPath": "$.input",
                        "Output": "{% $states.input %}",
                    },
                },
            },
            [
                (
                    "Additional properties are not allowed ('Output' was unexpected)",
                    ["Definition", "States", "JSONPath", "Output"],
                ),
                (
                    "Additional properties are not allowed ('InputPath' was unexpected)",
                    ["Definition", "States", "JSONata", "InputPath"],
                ),
            ],
        ),
        *(
            (
                f"Parallel state with Parameters {parameters!r}",
                {
                    "StartAt": "Parallel",
                    "States": {
                        "Parallel": {
                            "Type": "Parallel",
                            "Parameters": parameters,
                            "Branches": [
                                {
                                    "StartAt": "Branch",
                                    "States": {"Branch": {"Type": "Succeed"}},
                                }
                            ],
                            "End": True,
                        },
                    },
                },
                [],
            )
            for parameters in ("foo", [], {"a": 1})
        ),
        (
            "Parallel state fields follow the query language",
            {
                "StartAt": "JSONPath",
                "States": {
                    "JSONPath": {
                        "Type": "Parallel",
                        "Parameters": {"uuid.$": "States.UUID()"},
                        "ResultSelector": {"first.$": "$[0]"},
                        "Branches": [
                            {
                                "StartAt": "Branch",
                                "States": {"Branch": {"Type": "Succeed"}},
                            }
                        ],
                        "Next": "JSONata",
                    },
                    "JSONata": {
                        "Type": "Parallel",
                        "QueryLanguage": "JSONata",
                        "Parameters": {"uuid": "{% $uuid() %}"},
                        "Arguments": {"uuid": "{% $uuid() %}"},
                        "Branches": [
                            {
                                "StartAt": "Branch",
                                "States": {"Branch": {"Type": "Succeed"}},
                            }
                        ],
                        "End": True,
                    },
                },
            },
            [
                (
                    "Additional properties are not allowed ('Parameters' was unexpected)",
                    ["Definition", "States", "JSONata", "Parameters"],
                ),
            ],
        ),
    ],
)
@pytest.mark.parametrize(
    "template",
    [
        {
            "Parameters": {
                "QueryLanguage": {"Type": "String"},
                "Timeout": {"Type": "Number"},
            },
            "Conditions": {
                "IsJSONata": {"Fn::Equals": [{"Ref": "QueryLanguage"}, "JSONata"]}
            },
        }
    ],
    indirect=True,
)
def test_query_language(name, definition, expected, rule, validator):
    errs = list(rule.validate(validator, {}, {"Definition": definition}, {}))
    # unknown errors come from unresolvable values and never become matches
    errs = [err for err in errs if not err.unknown]
    assert [(err.message, list(err.path)) for err in errs] == expected, (
        f"{name!r} test failed with {errs!r}"
    )
    assert all(err.rule is rule for err in errs), f"{name!r} errors not from {rule.id}"
