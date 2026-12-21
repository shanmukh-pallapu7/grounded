"""Policy and answer pairs for the CLI and tests."""

REFERENCE = "Orders can be cancelled before dispatch. Delivery takes 3 days. Express delivery costs 9 dollars."

EXAMPLES = {
    "Supported": (REFERENCE, "Delivery takes 3 days."),
    "Unsupported": (REFERENCE, "We offer free gift wrapping."),
    "Mixed": (REFERENCE, "Express delivery costs 9 dollars. It is refunded if your parcel is late."),
}
