import plistlib
from typing_extensions import Optional, Callable
from langchain_community.document_loaders import PyPDFLoader
import pandas as pd
from typing import TypedDict, Dict, Any, List
from langgraph.graph import StateGraph, END, START
from langchain_openrouter import ChatOpenRouter
from dotenv import load_dotenv
from pathlib import Path
#from IPython.display import display, Markdown

load_dotenv()

# Load warranty claims CSV & Warranty Policy Data
claims_df = pd.read_csv(Path("data") / "warranty_claims.csv")
loader = PyPDFLoader(Path("data") / "AutoDrive_Warranty_Policy_2025.pdf")
policy_docs = loader.load()
policy_text = " ".join([doc.page_content for doc in policy_docs])

#Load the LLM
llm_model = ChatOpenRouter (model="nvidia/nemotron-3.5-super-vl:free", temperature=0)

#Defining the State
class ClaimState(TypedDict):
    claim : Dict [str , Any]
    policy_check : str
    fraud_score : float
    evidence : str 
    decision : str 
    trace : List


#####Building Nodes functions    
#01 - building the policy agent 

def policy_agent (state: ClaimState) -> ClaimState:
    claim = state ["claim"]
    vtype = "Four-wheeler" if "Four-wheeler" in claim ["model"] else "Two-wheeler"

    prompt = f"""
    You are warranty compliance officer.
    Policy manual : {policy_text}
    vehicle type: {vtype}
    claim details : {claim}
    Based on warranty days,mileage and covered parts,
    is this claim covered under the policy?
    Answer with :"Covered by Policy" or "Not Covered by Policy".
    """

    response = llm_model.invoke(prompt)
    res_text = response.content.strip()
    state.setdefault("trace", []).append({
        "agent": "policy_check_agent",
        "prompt": prompt,
        "response": res_text,
    })
    state["policy_check"] = res_text
    return state

#02 - building the fraud Scoring agent 

def fraud_scoring_agent (state:ClaimState) -> ClaimState:
    claim = state["claim"]
    policy_check = state["policy_check"]
    prompt= f"""
    you are a fraud detection expert.
    Policy manual : {policy_text}
    claim details : {claim}
    policy_validation : {policy_check}
    Analyze whether this claim looks fraudulent.
    Return only a number between 0 and 1 (fraud likelyhood score)
    """
    response = llm_model.invoke(prompt)
    res_text = response.content.strip()

    try:
        score = float(res_text)
    except:
        score = 0.5
    state.setdefault("trace", []).append({
        "agent": "fraud_scoring_agent",
        "prompt": prompt,
        "response": res_text,
    })
    state["fraud_score"] = score
    return state

#03 - building the evidence collector agent 

def evidence_collector_agent (state:ClaimState) -> ClaimState:
    claim = state["claim"]
    fraud_score = state["fraud_score"]
    prompt= f"""
    You are tasked with collecting evidence for claim review.
    policy manual : {policy_text}
    claim_details : {claim}
    fraud score : {fraud_score}
    compare claim against the policy manual and fraud indicators
    list any red flags or violations found. If none, say "no issues" 
    """
    response = llm_model.invoke(prompt)
    res_text = response.content.strip()
    state.setdefault("trace", []).append({
        "agent": "evidence_collector_agent",
        "prompt": prompt,
        "response": res_text,
    })
    state["evidence"] = res_text
    return state


#04 - building the action agent

def action_agent (state:ClaimState) -> ClaimState:
    claim = state.get("claim" , {})
    policy_check = state["policy_check"]
    fraud_score = state["fraud_score"]
    evidence = state["evidence"]

    prompt = f"""
    You are a warranty adjudicator. Given the following information about a warranty claim, choose one of three actions: "Approve claim", "Reject claim", or "Escalate to HITL" (human-in-the-loop for manual review).

    Provide your answer as a single decision on the first line, and then a short (1-2 sentence) justification on the following line.

    Policy manual (for reference):
    {policy_text}

    Claim details: {claim}

    Policy check result: {policy_check}
    Fraud score (0-1): {fraud_score}
    Evidence / red flags found: {evidence}

    Important: If the policy_check indicates the claim is "Not covered by policy" or the evidence highlights a direct policy violation (e.g., part not covered), prefer "Reject claim" unless strong justification exists to approve. If the evidence is ambiguous, but fraud score is moderately high (>0.5), choose "Escalate to HITL".
    """
    decision_text=""
    try:
        response= llm_model.invoke(prompt)
        res_text=response.content.strip()
        first_line=res_text.splitlines()[0].strip()
        normalized=first_line.lower()
        if "approve" in normalized:
            decision_text="Approve Claim"
        elif "reject" in normalized:
            decision_text = "Reject Claim"
        elif "escalate" in normalized or "hitl" in normalized or "human" in normalized:
            decision_text = "Escalate To HITL"
        else:
            decision_text=""
         # Record the full LLM response in the trace
        state.setdefault("trace", []).append({
            "agent": "action_agent",
            "prompt": prompt,
            "response": res_text,
        })
        
    except Exception:
        # LLM failed — leave res_text empty and fall back
        res_text = ""

    # If LLM didn't produce a clear decision, use conservative rule-based fallback
    if not decision_text:
        if policy_check == "Not covered by policy":
            decision_text = "Reject Claim"
        elif fraud_score > 0.5:
            decision_text = "Escalate to HITL"
        else:
            decision_text = "Approve Claim"
        # record fallback decision step in trace (clear about being rule-based)
        state.setdefault("trace", []).append({
            "agent": "action_agent",
            "prompt": "(rule-based fallback)",
            "response": decision_text,
        })
    state["decision"] = decision_text
    return state
            
 
#build the graph structure 
builder = StateGraph(ClaimState)
builder.add_node("policy_agent",policy_agent)
builder.add_node("fraud_scoring_agent",fraud_scoring_agent)
builder.add_node("evidence_collector_agent",evidence_collector_agent)
builder.add_node("action_agent",action_agent)

builder.add_edge(START,"policy_agent")
builder.add_edge("policy_agent","fraud_scoring_agent")
builder.add_edge("fraud_scoring_agent","evidence_collector_agent")
builder.add_edge("evidence_collector_agent","action_agent")
builder.add_edge("action_agent",END)

app=builder.compile()

#getting visualization code for graph structure
#mermaid_code = app.get_graph().draw_mermaid()
#print(mermaid_code)

# testing our graph workflow
# results = []

# for idx, row in claims_df.iterrows():
#     state = app.invoke({"claim": row.to_dict()})
#     results.append({
#         "claim_id": row["claim_id"],
#         "model": row["model"],
#         "decision": state["decision"],
#         "policy_check": state["policy_check"],
#         "fraud_score": state["fraud_score"],
#         "evidence": state["evidence"]
#     })

# results_df = pd.DataFrame(results)
# print(results_df)
# print(state)


def process_claims(claims_df: pd.DataFrame, progress_callback: Optional[Callable[[int, int], None]] = None) -> pd.DataFrame:
    """Process claims and return a flattened DataFrame.

    Args:
        claims_df: input claims as a DataFrame (each row a claim)
        progress_callback: optional callable(current, total) to report progress

    Returns:
        DataFrame with original claim columns plus: policy_check, fraud_score, evidence, decision
    """
    results = []
    total = len(claims_df)
    for i, (_, claim_row) in enumerate(claims_df.iterrows(), start=1):
        claim_dict = claim_row.to_dict()
        state = ClaimState(claim=claim_dict, policy_check="", fraud_score=0.0, evidence="", decision="")
        state = policy_agent(state)
        state = fraud_scoring_agent(state)
        state = evidence_collector_agent(state)
        state = action_agent(state)
      
        # Flatten: merge original claim columns with generated outputs
        flat = dict(claim_dict)
        flat.update({
            "policy_check": state.get("policy_check", ""),
            "fraud_score": state.get("fraud_score", 0.0),
            "evidence": state.get("evidence", ""),
            "decision": state.get("decision", ""),
            "agent_trace": state.get("trace", []),
        })
        results.append(flat)

        # report progress if callback provided
        if progress_callback:
            try:
                progress_callback(i, total)
            except Exception:
                # ignore progress callback failures
                pass

    return pd.DataFrame(results)