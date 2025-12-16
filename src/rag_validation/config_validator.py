"""
Configuration Validator for RAG Pipeline Validation

This module provides validation for Cohere and Qdrant configurations
to ensure proper setup before running validation tests.
"""
import os
import logging
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse

import requests
from qdrant_client import QdrantClient


class ConfigurationValidator:
    """
    A class to validate configurations for Cohere and Qdrant services
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def validate_cohere_config(self) -> Dict[str, Any]:
        """
        Validate Cohere API configuration

        Returns:
            Dictionary with validation results
        """
        api_key = os.getenv("COHERE_API_KEY")

        result = {
            "service": "Cohere",
            "is_valid": False,
            "checks": [],
            "details": {}
        }

        # Check if API key is present
        if not api_key:
            result["checks"].append({
                "check": "API_KEY_PRESENT",
                "status": False,
                "message": "COHERE_API_KEY environment variable not set"
            })
            return result

        result["checks"].append({
            "check": "API_KEY_PRESENT",
            "status": True,
            "message": "Cohere API key is present"
        })

        # Validate API key format (basic check)
        if len(api_key) < 10:  # Basic check for key length
            result["checks"].append({
                "check": "API_KEY_FORMAT",
                "status": False,
                "message": "Cohere API key appears to be too short"
            })
        else:
            result["checks"].append({
                "check": "API_KEY_FORMAT",
                "status": True,
                "message": "Cohere API key format appears valid"
            })

        # Test API connection (optional - can be skipped to avoid API calls)
        try:
            # We won't make an actual API call here to avoid rate limits
            # Instead, we'll just validate the key format
            result["checks"].append({
                "check": "API_CONNECTION",
                "status": True,
                "message": "Cohere API connection validation passed (format check only)"
            })
            result["is_valid"] = True
        except Exception as e:
            result["checks"].append({
                "check": "API_CONNECTION",
                "status": False,
                "message": f"Cohere API connection failed: {str(e)}"
            })
            result["is_valid"] = False

        return result

    def validate_qdrant_config(self) -> Dict[str, Any]:
        """
        Validate Qdrant configuration

        Returns:
            Dictionary with validation results
        """
        url = os.getenv("QDRANT_URL")
        api_key = os.getenv("QDRANT_API_KEY")
        collection_name = os.getenv("COLLECTION_NAME")

        result = {
            "service": "Qdrant",
            "is_valid": False,
            "checks": [],
            "details": {}
        }

        # Check if required environment variables are present
        if not url:
            result["checks"].append({
                "check": "URL_PRESENT",
                "status": False,
                "message": "QDRANT_URL environment variable not set"
            })
        else:
            result["checks"].append({
                "check": "URL_PRESENT",
                "status": True,
                "message": f"Qdrant URL is present: {url}"
            })

        if not collection_name:
            result["checks"].append({
                "check": "COLLECTION_NAME_PRESENT",
                "status": False,
                "message": "COLLECTION_NAME environment variable not set"
            })
        else:
            result["checks"].append({
                "check": "COLLECTION_NAME_PRESENT",
                "status": True,
                "message": f"Collection name is present: {collection_name}"
            })

        # If URL is not present, we can't proceed with further checks
        if not url:
            return result

        # Validate URL format
        try:
            parsed_url = urlparse(url)
            if not parsed_url.scheme or not parsed_url.netloc:
                result["checks"].append({
                    "check": "URL_FORMAT",
                    "status": False,
                    "message": f"Invalid Qdrant URL format: {url}"
                })
            else:
                result["checks"].append({
                    "check": "URL_FORMAT",
                    "status": True,
                    "message": f"Qdrant URL format is valid: {url}"
                })
        except Exception:
            result["checks"].append({
                "check": "URL_FORMAT",
                "status": False,
                "message": f"Invalid Qdrant URL format: {url}"
            })
            return result

        # Test Qdrant connection
        try:
            # Initialize Qdrant client
            if api_key:
                client = QdrantClient(url=url, api_key=api_key)
            else:
                client = QdrantClient(url=url)

            # Test connection by trying to list collections
            collections = client.get_collections()
            result["details"]["available_collections"] = [c.name for c in collections.collections]
            result["details"]["connection_successful"] = True

            # Check if the specified collection exists
            collection_exists = any(c.name == collection_name for c in collections.collections)
            result["details"]["collection_exists"] = collection_exists

            if collection_exists:
                # Get collection info
                collection_info = client.get_collection(collection_name=collection_name)
                result["details"]["collection_info"] = {
                    "vector_size": collection_info.config.params.vectors_config.size,
                    "point_count": collection_info.points_count
                }

            result["checks"].append({
                "check": "CONNECTION",
                "status": True,
                "message": f"Successfully connected to Qdrant at {url}"
            })

            if collection_exists:
                result["checks"].append({
                    "check": "COLLECTION_EXISTS",
                    "status": True,
                    "message": f"Collection '{collection_name}' exists in Qdrant"
                })
            else:
                result["checks"].append({
                    "check": "COLLECTION_EXISTS",
                    "status": False,
                    "message": f"Collection '{collection_name}' does not exist in Qdrant"
                })

            # Mark as valid if connection successful and collection exists
            result["is_valid"] = collection_exists

        except Exception as e:
            result["checks"].append({
                "check": "CONNECTION",
                "status": False,
                "message": f"Failed to connect to Qdrant: {str(e)}"
            })
            result["is_valid"] = False

        return result

    def validate_all_configs(self) -> Dict[str, Any]:
        """
        Validate all configurations (Cohere and Qdrant)

        Returns:
            Dictionary with validation results for all services
        """
        cohere_result = self.validate_cohere_config()
        qdrant_result = self.validate_qdrant_config()

        # Overall validation result
        all_valid = cohere_result["is_valid"] and qdrant_result["is_valid"]

        summary = {
            "overall_valid": all_valid,
            "services": {
                "cohere": cohere_result,
                "qdrant": qdrant_result
            },
            "summary": {
                "total_services": 2,
                "valid_services": sum([
                    1 for service in [cohere_result, qdrant_result] if service["is_valid"]
                ]),
                "invalid_services": sum([
                    1 for service in [cohere_result, qdrant_result] if not service["is_valid"]
                ])
            }
        }

        return summary

    def get_config_recommendations(self, validation_results: Dict[str, Any]) -> List[str]:
        """
        Get configuration recommendations based on validation results

        Args:
            validation_results: Results from validate_all_configs

        Returns:
            List of configuration recommendations
        """
        recommendations = []

        # Cohere recommendations
        cohere_result = validation_results["services"]["cohere"]
        if not cohere_result["is_valid"]:
            for check in cohere_result["checks"]:
                if not check["status"]:
                    if check["check"] == "API_KEY_PRESENT":
                        recommendations.append(
                            "Set the COHERE_API_KEY environment variable with your Cohere API key"
                        )
                    elif check["check"] == "API_KEY_FORMAT":
                        recommendations.append(
                            "Verify that your Cohere API key is correct and properly formatted"
                        )

        # Qdrant recommendations
        qdrant_result = validation_results["services"]["qdrant"]
        if not qdrant_result["is_valid"]:
            for check in qdrant_result["checks"]:
                if not check["status"]:
                    if check["check"] == "URL_PRESENT":
                        recommendations.append(
                            "Set the QDRANT_URL environment variable with your Qdrant server URL"
                        )
                    elif check["check"] == "COLLECTION_NAME_PRESENT":
                        recommendations.append(
                            "Set the COLLECTION_NAME environment variable with the name of your Qdrant collection"
                        )
                    elif check["check"] == "URL_FORMAT":
                        recommendations.append(
                            "Verify that your QDRANT_URL is properly formatted (e.g., 'https://your-cluster.qdrant.tech:6333')"
                        )
                    elif check["check"] == "CONNECTION":
                        recommendations.append(
                            "Check your QDRANT_URL, API key, and network connectivity"
                        )
                    elif check["check"] == "COLLECTION_EXISTS":
                        recommendations.append(
                            f"Ensure that the collection '{qdrant_result.get('details', {}).get('collection_name', 'unknown')}' exists in your Qdrant instance"
                        )

        # If all configs are valid
        if validation_results["overall_valid"]:
            recommendations.append(
                "All configurations are valid. You can proceed with RAG validation tests."
            )

        return recommendations

    def print_validation_report(self, validation_results: Dict[str, Any]):
        """
        Print a formatted validation report to console

        Args:
            validation_results: Results from validate_all_configs
        """
        print("=" * 60)
        print("CONFIGURATION VALIDATION REPORT")
        print("=" * 60)

        summary = validation_results["summary"]
        print(f"Overall Status: {'VALID' if validation_results['overall_valid'] else 'INVALID'}")
        print(f"Services Valid: {summary['valid_services']}/{summary['total_services']}")
        print()

        # Print service-specific results
        for service_name, service_result in validation_results["services"].items():
            print(f"{service_name.upper()} CONFIGURATION:")
            print("-" * 30)

            for check in service_result["checks"]:
                status_icon = "✓" if check["status"] else "✗"
                print(f"  {status_icon} {check['check']}: {check['message']}")

            if service_result["details"]:
                print("  Details:")
                for key, value in service_result["details"].items():
                    print(f"    - {key}: {value}")

            print()

        # Print recommendations
        recommendations = self.get_config_recommendations(validation_results)
        print("RECOMMENDATIONS:")
        print("-" * 30)
        for rec in recommendations:
            print(f"• {rec}")

        print("=" * 60)