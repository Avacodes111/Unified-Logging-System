from logger import evaluation_logger, submission_logger, auth_logger

print("evaluation")
evaluation_logger.log("score_generated", {
    "user_id": "USR_001",
    "session_id": "SESS_2024_A1",
    "score": 87,
    "max_score": 100,
})

print("submission")
submission_logger.log("submission_received", {
    "session_id": "SESS_2024_A1",
    "question_id": "Q_005",
    "answer_length": 240,
})
submission_logger.log("answer_stored", {
    "session_id": "SESS_2024_A1",
    "question_id": "Q_005",
})

print("auth")
auth_logger.log("user_authenticated", {
    "user_id": "USR_001",
    "method": "token",
})
auth_logger.log("session_started", {
    "user_id": "USR_001",
    "session_id": "SESS_2024_A1",
})

print("done — check logs.db")