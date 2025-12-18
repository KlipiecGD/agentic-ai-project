from src.config.config import config
from src.logging_utils.logger import logger


def calculate_quality_score(
    completeness_score: float,
    relevance_score: float,
    clarity_score: float,
    depth_score: float,
) -> dict:
    """
    Tool function to calculate the final quality score from individual dimension scores.

    This tool takes the four evaluation scores and computes a weighted average
    to produce a final quality score normalized to 0.0-1.0 range.

    Args:
        completeness_score (float): Completeness score (0-10)
        relevance_score (float): Relevance score (0-10)
        clarity_score (float): Clarity score (0-10)
        depth_score (float): Depth score (0-10)

    Returns:
        dict: Dictionary containing:
            - final_score (float): Final quality score (0.0-1.0)
            - breakdown (dict): Individual scores for transparency
            - weights_used (dict): Weights applied from config
    """
    # Load weights from config
    weights = config.critique_agent.get(
        "weights",
        {"completeness": 0.25, "relevance": 0.25, "clarity": 0.25, "depth": 0.25},
    )

    # Validate weights sum to 1.0 (with small tolerance for floating point)
    weights_sum = sum(weights.values())
    if not (0.99 <= weights_sum <= 1.01):
        logger.warning(
            f"Weights sum to {weights_sum:.3f}, not 1.0. Using equal weights instead."
        )
        weights = {
            "completeness": 0.25,
            "relevance": 0.25,
            "clarity": 0.25,
            "depth": 0.25,
        }

    # Calculate weighted score
    weighted_score = (
        completeness_score * weights["completeness"]
        + relevance_score * weights["relevance"]
        + clarity_score * weights["clarity"]
        + depth_score * weights["depth"]
    )

    # Normalize to 0.0-1.0 (scores are 0-10)
    final_score = weighted_score / 10.0

    logger.info(
        f"Quality score calculated: {final_score:.3f} "
        f"(Completeness:{completeness_score:.1f}, Relevance:{relevance_score:.1f}, "
        f"Clarity:{clarity_score:.1f}, Depth:{depth_score:.1f})"
    )

    result = {
        "final_score": round(final_score, 3),
        "breakdown": {
            "completeness": completeness_score,
            "relevance": relevance_score,
            "clarity": clarity_score,
            "depth": depth_score,
        },
        "weights_used": weights,
    }

    return result


def decide_refinement(
    quality_score: float,
    critical_gaps_count: int,
    medium_gaps_count: int,
    low_gaps_count: int,
    iteration_count: int,
) -> dict:
    """
    Tool function to determine whether response refinement is needed.

    Decision logic (evaluated in order):
    1. If max_iterations reached - No refinement
    2. If any critical gaps exist - Refinement needed
    3. If quality_score < threshold - Refinement needed
    4. If medium gaps > medium_gaps_threshold - Refinement needed
    5. If total gaps > gap_count_threshold - Refinement needed
    5. Otherwise - No refinement needed

    Args:
        quality_score (float): Final quality score (0.0-1.0)
        critical_gaps_count (int): Number of critical severity gaps
        medium_gaps_count (int): Number of medium severity gaps
        low_gaps_count (int): Number of low severity gaps
        iteration_count (int): Current iteration number (0-indexed)

    Returns:
        dict: Dictionary containing:
            - needs_refinement (bool): Whether refinement is needed
            - reason (str): Explanation for the decision
            - triggered_rule (str): Which rule triggered the decision
            - gap_summary (dict): Breakdown of gaps by severity
            - iteration_status (str): Current iteration status
    """
    # Load thresholds from config
    quality_threshold = config.critique_agent.get("quality_threshold", 0.8)
    medium_gaps_count_threshold = config.critique_agent.get(
        "medium_gap_count_threshold", 2
    )
    gap_count_threshold = config.critique_agent.get("gap_count_threshold", 3)
    max_iterations = config.critique_agent.get("max_iterations", 3)

    total_gaps = critical_gaps_count + medium_gaps_count + low_gaps_count

    logger.info(
        f"Refinement decision - Iteration: {iteration_count}/{max_iterations}, "
        f"Score: {quality_score:.3f} (threshold: {quality_threshold}), "
        f"Gaps: {total_gaps} total ({critical_gaps_count} critical, "
        f"{medium_gaps_count} medium, {low_gaps_count} low), "
        f"Medium gaps threshold: {medium_gaps_count_threshold}, "
        f"Total gaps threshold: {gap_count_threshold}"
    )

    # Initialize result structure
    result = {
        "needs_refinement": False,
        "reason": "",
        "triggered_rule": "",
        "gap_summary": {
            "critical": critical_gaps_count,
            "medium": medium_gaps_count,
            "low": low_gaps_count,
            "total": total_gaps,
        },
        "iteration_status": f"{iteration_count}/{max_iterations}",
    }

    # Rule 1: Max iterations reached
    if iteration_count >= max_iterations:
        result["needs_refinement"] = False
        result["reason"] = (
            f"Maximum iterations ({max_iterations}) reached. Stopping refinement."
        )
        result["triggered_rule"] = "max_iterations_reached"
        logger.info("Max iterations reached - stopping refinement")
        return result

    # Rule 2: Critical gaps must be addressed
    if critical_gaps_count > 0:
        result["needs_refinement"] = True
        result["reason"] = (
            f"Found {critical_gaps_count} critical gap(s) that must be addressed."
        )
        result["triggered_rule"] = "critical_gaps_present"
        logger.info(f"{critical_gaps_count} critical gap(s) found - refinement needed")
        return result

    # Rule 3: Quality score below threshold
    if quality_score < quality_threshold:
        result["needs_refinement"] = True
        result["reason"] = (
            f"Quality score {quality_score:.3f} is below threshold {quality_threshold}."
        )
        result["triggered_rule"] = "quality_below_threshold"
        logger.info(
            f"Quality score {quality_score:.3f} below threshold "
            f"{quality_threshold} - refinement needed"
        )
        return result

    # Rule 4: Too many medium gaps
    if medium_gaps_count > (medium_gaps_count_threshold):
        result["needs_refinement"] = True
        result["reason"] = (
            f"Medium gaps ({medium_gaps_count}) exceed threshold ({medium_gaps_count_threshold})."
        )
        result["triggered_rule"] = "too_many_medium_gaps"
        logger.info(
            f"{medium_gaps_count} medium gaps exceed threshold "
            f"{medium_gaps_count_threshold} - refinement needed"
        )
        return result

    # Rule 5: Too many  gaps
    if total_gaps > gap_count_threshold:
        result["needs_refinement"] = True
        result["reason"] = (
            f"Total gaps ({total_gaps}) exceed threshold ({gap_count_threshold})."
        )
        result["triggered_rule"] = "too_many_gaps"
        logger.info(
            f"{total_gaps} gaps exceed threshold "
            f"{gap_count_threshold} - refinement needed"
        )
        return result

    # All criteria passed - no refinement needed
    result["needs_refinement"] = False
    result["reason"] = "Response meets all quality standards."
    result["triggered_rule"] = "quality_standards_met"
    logger.info("Response meets quality standards - no refinement needed")

    return result
