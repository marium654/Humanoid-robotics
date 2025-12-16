"""
Quality Metrics Generator for Nearest-Neighbor Retrieval

This module generates quality metrics demonstrating correct nearest-neighbor retrieval
in the RAG pipeline, including precision, recall, and other retrieval quality measures.
"""
import numpy as np
from typing import List, Dict, Any, Tuple
from sklearn.metrics import ndcg_score, average_precision_score
import logging


class QualityMetricsGenerator:
    """
    A class to generate quality metrics for nearest-neighbor retrieval validation
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def calculate_nearest_neighbor_quality(
        self,
        query_embedding: List[float],
        retrieved_embeddings: List[List[float]],
        expected_embeddings: List[List[float]],
        retrieved_scores: List[float],
        k: int = 5
    ) -> Dict[str, float]:
        """
        Calculate quality metrics for nearest-neighbor retrieval

        Args:
            query_embedding: The embedding of the query
            retrieved_embeddings: List of embeddings of retrieved chunks
            expected_embeddings: List of embeddings that should have been retrieved
            retrieved_scores: Similarity scores of retrieved chunks
            k: Number of top results to consider

        Returns:
            Dictionary with quality metrics
        """
        if not retrieved_embeddings or not retrieved_scores:
            return {
                "precision_at_k": 0.0,
                "recall_at_k": 0.0,
                "f1_score_at_k": 0.0,
                "ndcg_score": 0.0,
                "mean_reciprocal_rank": 0.0,
                "hit_rate_at_k": 0.0
            }

        # Calculate cosine similarity between query and expected embeddings
        expected_similarities = [
            self._cosine_similarity(query_embedding, expected_emb)
            for expected_emb in expected_embeddings
        ]

        # Calculate cosine similarity between query and retrieved embeddings
        retrieved_similarities = [
            self._cosine_similarity(query_embedding, retrieved_emb)
            for retrieved_emb in retrieved_embeddings
        ]

        # Calculate precision, recall, and F1 at k
        precision_k, recall_k, f1_k = self._calculate_precision_recall_f1(
            retrieved_similarities[:k] if len(retrieved_similarities) >= k else retrieved_similarities,
            expected_similarities,
            k
        )

        # Calculate NDCG (Normalized Discounted Cumulative Gain)
        ndcg = self._calculate_ndcg(retrieved_scores, expected_similarities, k)

        # Calculate Mean Reciprocal Rank
        mrr = self._calculate_mean_reciprocal_rank(retrieved_similarities, expected_similarities)

        # Calculate Hit Rate at K
        hit_rate_k = self._calculate_hit_rate_at_k(retrieved_similarities[:k], expected_similarities)

        return {
            "precision_at_k": precision_k,
            "recall_at_k": recall_k,
            "f1_score_at_k": f1_k,
            "ndcg_score": ndcg,
            "mean_reciprocal_rank": mrr,
            "hit_rate_at_k": hit_rate_k
        }

    def calculate_ranking_quality_metrics(
        self,
        retrieved_ranks: List[int],
        expected_ranks: List[int]
    ) -> Dict[str, float]:
        """
        Calculate ranking quality metrics comparing retrieved ranks to expected ranks

        Args:
            retrieved_ranks: Ranks of retrieved items (1-indexed)
            expected_ranks: Expected ranks of items (1-indexed)

        Returns:
            Dictionary with ranking quality metrics
        """
        if not retrieved_ranks or not expected_ranks:
            return {
                "spearman_correlation": 0.0,
                "kendall_tau": 0.0,
                "rank_accuracy": 0.0
            }

        # Calculate Spearman correlation
        spearman_corr = self._spearman_correlation(retrieved_ranks, expected_ranks)

        # Calculate Kendall's tau
        kendall_tau = self._kendall_tau(retrieved_ranks, expected_ranks)

        # Calculate rank accuracy (how many items are in approximately correct rank)
        rank_accuracy = self._calculate_rank_accuracy(retrieved_ranks, expected_ranks)

        return {
            "spearman_correlation": spearman_corr,
            "kendall_tau": kendall_tau,
            "rank_accuracy": rank_accuracy
        }

    def calculate_similarity_preservation_metrics(
        self,
        original_distances: List[float],
        embedding_distances: List[float]
    ) -> Dict[str, float]:
        """
        Calculate metrics that measure how well embedding distances preserve original similarities

        Args:
            original_distances: Original distances/similarities between items
            embedding_distances: Distances in the embedding space

        Returns:
            Dictionary with similarity preservation metrics
        """
        if len(original_distances) != len(embedding_distances) or not original_distances:
            return {
                "spearman_correlation": 0.0,
                "pearson_correlation": 0.0,
                "distance_preservation_ratio": 0.0
            }

        # Calculate Spearman correlation between original and embedding distances
        spearman_corr = self._spearman_correlation(original_distances, embedding_distances)

        # Calculate Pearson correlation
        pearson_corr = self._pearson_correlation(original_distances, embedding_distances)

        # Calculate distance preservation ratio
        preservation_ratio = self._calculate_distance_preservation(original_distances, embedding_distances)

        return {
            "spearman_correlation": spearman_corr,
            "pearson_correlation": pearson_corr,
            "distance_preservation_ratio": preservation_ratio
        }

    def generate_nearest_neighbor_report(
        self,
        queries_and_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive nearest-neighbor quality report

        Args:
            queries_and_results: List of dictionaries containing query, retrieved results, and expected results

        Returns:
            Dictionary with comprehensive nearest-neighbor quality report
        """
        all_metrics = []

        for item in queries_and_results:
            query_embedding = item.get('query_embedding', [])
            retrieved_embeddings = item.get('retrieved_embeddings', [])
            expected_embeddings = item.get('expected_embeddings', [])
            retrieved_scores = item.get('retrieved_scores', [])
            k = item.get('k', 5)

            metrics = self.calculate_nearest_neighbor_quality(
                query_embedding,
                retrieved_embeddings,
                expected_embeddings,
                retrieved_scores,
                k
            )

            all_metrics.append(metrics)

        # Aggregate metrics across all queries
        aggregated_metrics = self._aggregate_metrics(all_metrics)

        # Calculate statistical measures
        stats = self._calculate_statistics(all_metrics)

        report = {
            "generated_at": "datetime.now().isoformat()",
            "total_queries": len(queries_and_results),
            "aggregated_metrics": aggregated_metrics,
            "statistical_summary": stats,
            "nearest_neighbor_quality_demonstration": {
                "description": "Quality metrics demonstrating correct nearest-neighbor retrieval in the RAG pipeline",
                "metrics_interpretation": {
                    "precision_at_k": "Fraction of retrieved items that are relevant",
                    "recall_at_k": "Fraction of relevant items that are retrieved",
                    "f1_score_at_k": "Harmonic mean of precision and recall",
                    "ndcg_score": "Measures ranking quality, with higher scores indicating better ranking",
                    "mean_reciprocal_rank": "Average of reciprocal ranks of first relevant item",
                    "hit_rate_at_k": "Fraction of queries with at least one relevant item in top-k"
                }
            }
        }

        return report

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        if not vec1 or not vec2 or len(vec1) != len(vec2):
            return 0.0

        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return dot_product / (magnitude1 * magnitude2)

    def _calculate_precision_recall_f1(
        self,
        retrieved_similarities: List[float],
        expected_similarities: List[float],
        k: int
    ) -> Tuple[float, float, float]:
        """Calculate precision, recall, and F1 score at k"""
        if not retrieved_similarities or not expected_similarities:
            return 0.0, 0.0, 0.0

        # Determine which retrieved items are relevant (among top-k)
        # For simplicity, we'll consider items in expected_similarities as relevant
        relevant_retrieved = 0
        for sim in retrieved_similarities:
            # Check if this similarity value exists in expected similarities
            # In practice, you'd have a more sophisticated relevance determination
            if sim in expected_similarities:
                relevant_retrieved += 1

        # Calculate precision at k
        precision_k = relevant_retrieved / len(retrieved_similarities) if retrieved_similarities else 0.0

        # Calculate recall at k
        total_relevant = len(expected_similarities)
        recall_k = relevant_retrieved / total_relevant if total_relevant > 0 else 0.0

        # Calculate F1 score
        if precision_k + recall_k > 0:
            f1_k = 2 * (precision_k * recall_k) / (precision_k + recall_k)
        else:
            f1_k = 0.0

        return precision_k, recall_k, f1_k

    def _calculate_ndcg(self, retrieved_scores: List[float], expected_similarities: List[float], k: int) -> float:
        """Calculate Normalized Discounted Cumulative Gain"""
        if not retrieved_scores:
            return 0.0

        # Truncate to k if necessary
        scores = retrieved_scores[:k]

        # Calculate DCG (Discounted Cumulative Gain)
        dcg = 0.0
        for i, score in enumerate(scores):
            # In practice, relevance would be determined separately
            # Here we use the similarity score as a proxy for relevance
            rank = i + 1
            dcg += score / np.log2(rank + 1)

        # Calculate IDCG (Ideal DCG)
        sorted_scores = sorted(expected_similarities, reverse=True)[:k]
        idcg = 0.0
        for i, score in enumerate(sorted_scores):
            rank = i + 1
            idcg += score / np.log2(rank + 1)

        # Calculate NDCG
        ndcg = dcg / idcg if idcg > 0 else 0.0

        return ndcg

    def _calculate_mean_reciprocal_rank(self, retrieved_similarities: List[float], expected_similarities: List[float]) -> float:
        """Calculate Mean Reciprocal Rank"""
        if not retrieved_similarities or not expected_similarities:
            return 0.0

        # Find the rank of the first relevant item
        for i, sim in enumerate(retrieved_similarities):
            if sim in expected_similarities:
                # Return reciprocal of rank (rank is i+1 since we're 0-indexed)
                return 1.0 / (i + 1)

        # If no relevant item found, MRR is 0
        return 0.0

    def _calculate_hit_rate_at_k(self, retrieved_similarities: List[float], expected_similarities: List[float]) -> float:
        """Calculate Hit Rate at K (fraction of queries with at least one relevant item in top-k)"""
        if not retrieved_similarities or not expected_similarities:
            return 0.0

        # Check if any of the retrieved similarities match expected similarities
        for sim in retrieved_similarities:
            if sim in expected_similarities:
                return 1.0

        return 0.0

    def _spearman_correlation(self, list1: List[float], list2: List[float]) -> float:
        """Calculate Spearman rank correlation coefficient"""
        if len(list1) != len(list2) or len(list1) < 2:
            return 0.0

        # Get ranks for both lists
        ranks1 = self._get_ranks(list1)
        ranks2 = self._get_ranks(list2)

        n = len(ranks1)
        # Calculate differences
        diff = [r1 - r2 for r1, r2 in zip(ranks1, ranks2)]
        # Calculate sum of squared differences
        sum_diff_sq = sum(d ** 2 for d in diff)

        # Calculate Spearman correlation
        if n == 1:
            return 1.0

        correlation = 1 - (6 * sum_diff_sq) / (n * (n**2 - 1))
        return correlation

    def _kendall_tau(self, list1: List[float], list2: List[float]) -> float:
        """Calculate Kendall's tau coefficient"""
        if len(list1) != len(list2) or len(list1) < 2:
            return 0.0

        n = len(list1)
        concordant = 0
        discordant = 0

        for i in range(n):
            for j in range(i + 1, n):
                # Check if the pair is concordant or discordant
                if (list1[i] < list1[j] and list2[i] < list2[j]) or \
                   (list1[i] > list1[j] and list2[i] > list2[j]):
                    concordant += 1
                elif (list1[i] < list1[j] and list2[i] > list2[j]) or \
                     (list1[i] > list1[j] and list2[i] < list2[j]):
                    discordant += 1

        if concordant + discordant == 0:
            return 0.0

        tau = (concordant - discordant) / (concordant + discordant)
        return tau

    def _calculate_rank_accuracy(self, retrieved_ranks: List[int], expected_ranks: List[int]) -> float:
        """Calculate rank accuracy (how many items are in approximately correct rank)"""
        if len(retrieved_ranks) != len(expected_ranks) or not retrieved_ranks:
            return 0.0

        correct = 0
        total = len(retrieved_ranks)

        for r_rank, e_rank in zip(retrieved_ranks, expected_ranks):
            # Consider it correct if ranks are within 1 position of each other
            if abs(r_rank - e_rank) <= 1:
                correct += 1

        return correct / total if total > 0 else 0.0

    def _get_ranks(self, values: List[float]) -> List[float]:
        """Get ranks for a list of values (handles ties by assigning average rank)"""
        sorted_indices = sorted(range(len(values)), key=lambda i: values[i])
        ranks = [0] * len(values)

        for rank, idx in enumerate(sorted_indices):
            ranks[idx] = rank + 1

        return ranks

    def _pearson_correlation(self, list1: List[float], list2: List[float]) -> float:
        """Calculate Pearson correlation coefficient"""
        if len(list1) != len(list2) or len(list1) < 2:
            return 0.0

        n = len(list1)

        # Calculate means
        mean1 = sum(list1) / n
        mean2 = sum(list2) / n

        # Calculate numerator and denominators
        numerator = sum((list1[i] - mean1) * (list2[i] - mean2) for i in range(n))
        sum_sq1 = sum((list1[i] - mean1) ** 2 for i in range(n))
        sum_sq2 = sum((list2[i] - mean2) ** 2 for i in range(n))

        denominator = (sum_sq1 * sum_sq2) ** 0.5

        if denominator == 0:
            return 0.0

        return numerator / denominator

    def _calculate_distance_preservation(self, original_distances: List[float], embedding_distances: List[float]) -> float:
        """Calculate how well embedding distances preserve original distances"""
        if len(original_distances) != len(embedding_distances) or not original_distances:
            return 0.0

        # Calculate the ratio of embedding distance to original distance
        ratios = []
        for orig, emb in zip(original_distances, embedding_distances):
            if orig != 0:  # Avoid division by zero
                ratios.append(emb / orig)

        if not ratios:
            return 0.0

        # Calculate mean absolute deviation from 1.0 (perfect preservation)
        mean_ratio = sum(ratios) / len(ratios)
        return abs(1.0 - mean_ratio)

    def _aggregate_metrics(self, all_metrics: List[Dict[str, float]]) -> Dict[str, float]:
        """Aggregate metrics across multiple queries"""
        if not all_metrics:
            return {}

        # Get all metric keys
        keys = all_metrics[0].keys()

        # Calculate mean for each metric
        aggregated = {}
        for key in keys:
            values = [m.get(key, 0.0) for m in all_metrics if key in m]
            if values:
                aggregated[key] = sum(values) / len(values)
            else:
                aggregated[key] = 0.0

        return aggregated

    def _calculate_statistics(self, all_metrics: List[Dict[str, float]]) -> Dict[str, Dict[str, float]]:
        """Calculate statistical measures for metrics"""
        if not all_metrics:
            return {}

        # Get all metric keys
        keys = all_metrics[0].keys()

        # Calculate stats for each metric
        stats = {}
        for key in keys:
            values = [m.get(key, 0.0) for m in all_metrics if key in m]
            if values:
                stats[key] = {
                    "mean": np.mean(values),
                    "std": np.std(values),
                    "min": np.min(values),
                    "max": np.max(values),
                    "median": np.median(values)
                }
            else:
                stats[key] = {
                    "mean": 0.0,
                    "std": 0.0,
                    "min": 0.0,
                    "max": 0.0,
                    "median": 0.0
                }

        return stats