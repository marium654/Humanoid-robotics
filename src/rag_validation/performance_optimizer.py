"""
Performance Optimizer for RAG Pipeline Validation

This module provides performance optimization based on validation results,
including query optimization, caching strategies, and vector search improvements.
"""
import time
import logging
from typing import Dict, Any, List, Optional, Callable
from functools import wraps
from collections import OrderedDict
import numpy as np

from .metrics_calculator import MetricsCalculator
from .qdrant_client_wrapper import QdrantClientWrapper


class PerformanceOptimizer:
    """
    A class to optimize RAG pipeline performance based on validation results
    """

    def __init__(self, qdrant_wrapper: QdrantClientWrapper, metrics_calculator: MetricsCalculator):
        self.qdrant_wrapper = qdrant_wrapper
        self.metrics_calculator = metrics_calculator
        self.logger = logging.getLogger(__name__)

        # Query result cache
        self.query_cache = OrderedDict()
        self.max_cache_size = 1000  # Maximum number of cached queries

        # Performance tracking
        self.query_performance_history = []

    def optimize_query_performance(self, validation_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize query performance based on validation results

        Args:
            validation_results: Results from validation tests

        Returns:
            Dictionary with optimization recommendations
        """
        recommendations = {
            "optimizations_applied": [],
            "expected_improvement": 0.0,
            "implementation_priority": []
        }

        # Analyze performance metrics
        performance_metrics = validation_results.get("validation_results", {}).get("performance", {}).get("metrics", {})

        avg_latency = performance_metrics.get("avg_latency_ms", 0)
        p95_latency = performance_metrics.get("p95_latency_ms", 0)

        # Check if latency exceeds threshold
        if avg_latency > 200 or p95_latency > 200:
            recommendations["optimizations_applied"].append("Query caching implementation")
            recommendations["expected_improvement"] += 0.3  # 30% improvement estimate
            recommendations["implementation_priority"].append({
                "optimization": "Implement query result caching",
                "impact": "high",
                "effort": "medium",
                "expected_reduction_ms": min(avg_latency * 0.3, 100)  # Cap at 100ms reduction
            })

        # Check for other performance issues
        if performance_metrics.get("max_latency_ms", 0) > 500:
            recommendations["optimizations_applied"].append("Query complexity analysis")
            recommendations["expected_improvement"] += 0.15  # 15% improvement estimate
            recommendations["implementation_priority"].append({
                "optimization": "Analyze high-latency queries",
                "impact": "medium",
                "effort": "high",
                "expected_reduction_ms": 50  # Conservative estimate
            })

        return recommendations

    def implement_caching_strategy(self, max_cache_size: int = 1000):
        """
        Implement a caching strategy for query results

        Args:
            max_cache_size: Maximum number of cached items
        """
        self.max_cache_size = max_cache_size
        self.logger.info(f"Caching strategy implemented with max size: {max_cache_size}")

    def cache_query_result(self, query_hash: str, result: Any):
        """
        Cache a query result

        Args:
            query_hash: Hash of the query text
            result: The query result to cache
        """
        # Remove oldest item if cache is full
        if len(self.query_cache) >= self.max_cache_size:
            self.query_cache.popitem(last=False)

        self.query_cache[query_hash] = {
            "result": result,
            "timestamp": time.time(),
            "access_count": 1
        }

    def get_cached_result(self, query_hash: str) -> Optional[Any]:
        """
        Get a cached query result if available

        Args:
            query_hash: Hash of the query text

        Returns:
            Cached result if available, None otherwise
        """
        cached = self.query_cache.get(query_hash)
        if cached:
            # Update access count
            cached["access_count"] += 1
            cached["timestamp"] = time.time()
            # Move to end to mark as recently used
            self.query_cache.move_to_end(query_hash)
            return cached["result"]
        return None

    def optimize_vector_search(self, query_embedding: List[float], top_k: int = 5) -> Dict[str, Any]:
        """
        Optimize vector search parameters based on query characteristics

        Args:
            query_embedding: The embedding for the query
            top_k: Number of results to return

        Returns:
            Dictionary with optimized search parameters
        """
        # Default optimization parameters
        optimized_params = {
            "search_params": {
                "hnsw_ef": 16,  # Higher for more accurate but slower search
                "exact": False   # Use approximate search for speed
            },
            "optimization_applied": []
        }

        # For performance-critical queries, we might want to use exact search
        # But this is slower, so we balance based on requirements
        if top_k <= 3:
            # For small k, we can afford more accurate search
            optimized_params["search_params"]["hnsw_ef"] = 32
            optimized_params["optimization_applied"].append("Increased HNSW ef for accuracy")
        elif top_k > 10:
            # For large k, optimize for speed
            optimized_params["search_params"]["hnsw_ef"] = 8
            optimized_params["optimization_applied"].append("Decreased HNSW ef for speed")

        return optimized_params

    def analyze_query_patterns(self, query_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze query patterns to identify optimization opportunities

        Args:
            query_history: List of query execution records

        Returns:
            Analysis results with optimization opportunities
        """
        if not query_history:
            return {"optimization_opportunities": []}

        # Extract performance data
        latencies = [q.get("latency_ms", 0) for q in query_history if "latency_ms" in q]
        query_types = [q.get("query_type", "unknown") for q in query_history]

        analysis = {
            "total_queries": len(query_history),
            "avg_latency": np.mean(latencies) if latencies else 0,
            "p95_latency": np.percentile(latencies, 95) if latencies else 0,
            "max_latency": np.max(latencies) if latencies else 0,
            "query_type_distribution": {},
            "optimization_opportunities": []
        }

        # Count query types
        for qtype in query_types:
            analysis["query_type_distribution"][qtype] = analysis["query_type_distribution"].get(qtype, 0) + 1

        # Identify optimization opportunities
        if analysis["avg_latency"] > 200:
            analysis["optimization_opportunities"].append({
                "opportunity": "High average latency",
                "description": "Average latency exceeds 200ms threshold",
                "recommendation": "Implement caching and optimize vector search parameters",
                "estimated_improvement": "30-50% reduction in latency"
            })

        if analysis["p95_latency"] > 500:
            analysis["optimization_opportunities"].append({
                "opportunity": "High p95 latency",
                "description": "95th percentile latency is very high",
                "recommendation": "Analyze and optimize slowest queries",
                "estimated_improvement": "Significant improvement in tail latency"
            })

        # Identify frequently asked queries for caching
        query_texts = [q.get("query_text", "") for q in query_history if "query_text" in q]
        query_counts = {}
        for qtext in query_texts:
            query_counts[qtext] = query_counts.get(qtext, 0) + 1

        frequent_queries = {q: count for q, count in query_counts.items() if count > 5}
        if frequent_queries:
            analysis["optimization_opportunities"].append({
                "opportunity": "Frequently asked queries",
                "description": f"Found {len(frequent_queries)} queries asked more than 5 times",
                "recommendation": "Cache results for these queries",
                "estimated_improvement": "Near-zero latency for cached queries"
            })

        return analysis

    def optimize_embedding_generation(self, text: str) -> List[float]:
        """
        Optimize embedding generation for better performance

        Args:
            text: Input text to generate embedding for

        Returns:
            Generated embedding vector
        """
        # In a real implementation, this might involve:
        # - Text preprocessing to remove noise
        # - Batch processing for multiple texts
        # - Caching embeddings for common phrases
        # - Using a lighter model for initial filtering
        pass

    def generate_optimization_report(self, validation_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a comprehensive performance optimization report

        Args:
            validation_results: Results from validation tests

        Returns:
            Dictionary with optimization report
        """
        # Get performance optimization recommendations
        perf_optimizations = self.optimize_query_performance(validation_results)

        # Analyze query patterns if available
        query_history = validation_results.get("query_history", [])
        pattern_analysis = self.analyze_query_patterns(query_history)

        report = {
            "report_id": f"perf_optimization_report_{int(time.time())}",
            "generated_at": time.time(),
            "optimization_summary": {
                "total_recommendations": len(perf_optimizations["implementation_priority"]),
                "expected_overall_improvement": perf_optimizations["expected_improvement"],
                "high_priority_optimizations": [
                    opt for opt in perf_optimizations["implementation_priority"]
                    if opt["impact"] == "high"
                ]
            },
            "performance_analysis": {
                "current_bottlenecks": self._identify_bottlenecks(validation_results),
                "latency_distribution": self._analyze_latency_distribution(validation_results)
            },
            "recommended_optimizations": perf_optimizations,
            "pattern_analysis": pattern_analysis,
            "implementation_roadmap": self._create_implementation_roadmap(
                perf_optimizations["implementation_priority"]
            ),
            "expected_outcomes": {
                "estimated_latency_reduction": self._estimate_latency_reduction(
                    perf_optimizations["implementation_priority"]
                ),
                "estimated_accuracy_improvement": 0.0,  # Performance optimizations might not affect accuracy directly
                "estimated_cost_reduction": self._estimate_cost_reduction(
                    perf_optimizations["implementation_priority"]
                )
            }
        }

        return report

    def _identify_bottlenecks(self, validation_results: Dict[str, Any]) -> List[Dict[str, str]]:
        """Identify performance bottlenecks in validation results"""
        bottlenecks = []

        # Check for high latency issues
        perf_results = validation_results.get("validation_results", {}).get("performance", {})
        perf_metrics = perf_results.get("metrics", {})

        if perf_metrics.get("avg_latency_ms", 0) > 200:
            bottlenecks.append({
                "type": "high_latency",
                "severity": "high",
                "description": f"Average latency {perf_metrics['avg_latency_ms']:.2f}ms exceeds threshold of 200ms",
                "location": "query_processing"
            })

        if perf_metrics.get("max_latency_ms", 0) > 1000:
            bottlenecks.append({
                "type": "extreme_latency",
                "severity": "critical",
                "description": f"Maximum latency {perf_metrics['max_latency_ms']:.2f}ms is extremely high",
                "location": "query_processing"
            })

        return bottlenecks

    def _analyze_latency_distribution(self, validation_results: Dict[str, Any]) -> Dict[str, float]:
        """Analyze the distribution of latencies"""
        perf_results = validation_results.get("validation_results", {}).get("performance", {})
        perf_metrics = perf_results.get("metrics", {})

        return {
            "avg_latency_ms": perf_metrics.get("avg_latency_ms", 0),
            "p50_latency_ms": perf_metrics.get("p50_latency_ms", 0),
            "p95_latency_ms": perf_metrics.get("p95_latency_ms", 0),
            "p99_latency_ms": perf_metrics.get("p99_latency_ms", 0),
            "max_latency_ms": perf_metrics.get("max_latency_ms", 0),
            "latency_std_dev": perf_metrics.get("avg_latency_ms", 0) * 0.2  # Placeholder
        }

    def _create_implementation_roadmap(self, optimizations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create an implementation roadmap for optimizations"""
        # Sort optimizations by impact and effort
        roadmap = []

        # High impact, low effort optimizations first
        high_low = [opt for opt in optimizations if opt["impact"] == "high" and opt["effort"] == "low"]
        roadmap.extend([{"priority": "high", **opt} for opt in high_low])

        # High impact, medium effort next
        high_medium = [opt for opt in optimizations if opt["impact"] == "high" and opt["effort"] == "medium"]
        roadmap.extend([{"priority": "high", **opt} for opt in high_medium])

        # Medium impact optimizations
        medium_opt = [opt for opt in optimizations if opt["impact"] == "medium"]
        roadmap.extend([{"priority": "medium", **opt} for opt in medium_opt])

        # Low impact optimizations
        low_opt = [opt for opt in optimizations if opt["impact"] == "low"]
        roadmap.extend([{"priority": "low", **opt} for opt in low_opt])

        return roadmap

    def _estimate_latency_reduction(self, optimizations: List[Dict[str, Any]]) -> float:
        """Estimate total latency reduction from optimizations"""
        total_reduction = 0.0
        for opt in optimizations:
            reduction = opt.get("expected_reduction_ms", 0)
            total_reduction += reduction
        return total_reduction

    def _estimate_cost_reduction(self, optimizations: List[Dict[str, Any]]) -> float:
        """Estimate cost reduction from optimizations"""
        # Cost reduction comes from reduced API calls (due to caching) and faster processing
        cost_reduction = 0.0
        for opt in optimizations:
            if "cache" in opt["optimization"].lower():
                cost_reduction += 0.2  # 20% cost reduction estimate for caching
        return min(cost_reduction, 1.0)  # Cap at 100%

    def apply_optimizations(self, optimization_plan: Dict[str, Any]):
        """
        Apply optimizations based on the optimization plan

        Args:
            optimization_plan: Plan containing optimizations to apply
        """
        applied_optimizations = []

        # Apply caching optimizations
        cache_optimizations = [opt for opt in optimization_plan.get("implementation_priority", [])
                              if "cache" in opt["optimization"].lower()]
        if cache_optimizations:
            cache_size = 1000  # Default
            for opt in cache_optimizations:
                if "size" in opt:
                    cache_size = opt["size"]
            self.implement_caching_strategy(cache_size)
            applied_optimizations.append("Caching strategy implemented")

        # Apply other optimizations as needed
        for opt in optimization_plan.get("implementation_priority", []):
            if "vector search" in opt["optimization"].lower():
                # Vector search optimizations would be applied at query time
                applied_optimizations.append("Vector search optimization prepared")

        self.logger.info(f"Applied optimizations: {applied_optimizations}")
        return applied_optimizations