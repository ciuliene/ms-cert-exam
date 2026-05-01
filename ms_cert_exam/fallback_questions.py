"""Built-in fallback questions used when AI generation is unavailable."""

from ms_cert_exam.models import Question

# A small generic cloud-question bank so the app is runnable out-of-the-box.
_FALLBACK_QUESTIONS: list[dict] = [
    {
        "question": "Which Azure service is best suited for hosting a static website?",
        "options": [
            "Azure App Service",
            "Azure Blob Storage",
            "Azure Kubernetes Service",
            "Azure Functions",
        ],
        "correct_index": 1,
        "explanation": "Azure Blob Storage static website hosting is the most cost-effective and simple solution for serving static content.",
        "topic": "Azure Storage",
    },
    {
        "question": "What is the primary benefit of Azure Availability Zones?",
        "options": [
            "They reduce network latency globally.",
            "They provide high availability within a region by using physically separate datacenters.",
            "They automatically scale compute resources.",
            "They encrypt data at rest by default.",
        ],
        "correct_index": 1,
        "explanation": "Availability Zones are unique physical locations within an Azure region, each with independent power, cooling, and networking.",
        "topic": "Azure Architecture",
    },
    {
        "question": "In Microsoft Entra ID (formerly Azure AD), what is a 'Tenant'?",
        "options": [
            "A virtual network segment.",
            "A dedicated instance of the service that an organization receives.",
            "A subscription billing unit.",
            "A role assignment scope.",
        ],
        "correct_index": 1,
        "explanation": "A tenant represents an organization in Entra ID and is a dedicated instance of the directory service.",
        "topic": "Identity",
    },
    {
        "question": "Which PowerShell cmdlet creates a new resource group in Azure?",
        "options": [
            "New-AzResource",
            "New-AzResourceGroup",
            "Set-AzResourceGroup",
            "Add-AzResourceGroup",
        ],
        "correct_index": 1,
        "explanation": "New-AzResourceGroup is the correct cmdlet to create a new Azure resource group.",
        "topic": "Azure Management",
    },
    {
        "question": "What does ARM stand for in the context of Azure?",
        "options": [
            "Azure Resource Manager",
            "Azure Remote Monitoring",
            "Azure Recovery Module",
            "Azure Runtime Model",
        ],
        "correct_index": 0,
        "explanation": "Azure Resource Manager (ARM) is the deployment and management service for Azure.",
        "topic": "Azure Management",
    },
    {
        "question": "Which of the following is a valid Azure support plan?",
        "options": [
            "Basic, Developer, Standard, Professional Direct",
            "Free, Starter, Business, Enterprise",
            "Community, Partner, Premier, Ultimate",
            "Lite, Plus, Pro, Max",
        ],
        "correct_index": 0,
        "explanation": "Microsoft offers Basic (free), Developer, Standard, and Professional Direct support plans.",
        "topic": "Azure Pricing & Support",
    },
    {
        "question": "Which Azure service provides a fully managed event routing service using a publish-subscribe model?",
        "options": [
            "Azure Service Bus",
            "Azure Event Grid",
            "Azure Queue Storage",
            "Azure Relay",
        ],
        "correct_index": 1,
        "explanation": "Azure Event Grid is a fully managed event service that enables event-driven reactive programming.",
        "topic": "Azure Messaging",
    },
    {
        "question": "What is the purpose of an Azure Network Security Group (NSG)?",
        "options": [
            "To encrypt traffic between VNets.",
            "To filter network traffic to and from Azure resources in a virtual network.",
            "To provide DNS resolution for virtual machines.",
            "To monitor network performance metrics.",
        ],
        "correct_index": 1,
        "explanation": "NSGs contain security rules that allow or deny inbound/outbound network traffic to Azure resources.",
        "topic": "Azure Networking",
    },
    {
        "question": "Which storage redundancy option keeps six copies of your data across three Azure availability zones?",
        "options": [
            "Locally-redundant storage (LRS)",
            "Zone-redundant storage (ZRS)",
            "Geo-redundant storage (GRS)",
            "Geo-zone-redundant storage (GZRS)",
        ],
        "correct_index": 3,
        "explanation": "GZRS combines ZRS (three copies in separate availability zones) with geo-replication to a secondary region for a total of six copies.",
        "topic": "Azure Storage",
    },
    {
        "question": "Which Microsoft 365 compliance center feature helps identify sensitive data across the organization?",
        "options": [
            "eDiscovery",
            "Sensitivity labels",
            "Content search",
            "Data loss prevention (DLP) policies",
        ],
        "correct_index": 3,
        "explanation": "DLP policies can identify, monitor, and automatically protect sensitive information across Microsoft 365.",
        "topic": "Microsoft 365 Compliance",
    },
]


def get_fallback_questions(count: int = 10) -> list[Question]:
    """Return a shuffled subset of built-in fallback questions."""
    import random

    shuffled = list(_FALLBACK_QUESTIONS)
    random.shuffle(shuffled)
    selected = shuffled[:count]

    questions = []
    for i, item in enumerate(selected):
        questions.append(
            Question(
                id=f"fb_{i:03d}",
                question=item["question"],
                options=item["options"],
                correct_index=item["correct_index"],
                explanation=item["explanation"],
                topic=item["topic"],
            )
        )
    return questions
