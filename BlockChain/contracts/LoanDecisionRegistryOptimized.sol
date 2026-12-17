
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract LoanDecisionRegistryOptimized {
    enum LoanStatus {
        Pending,
        Approved,
        Rejected
    }

    // Storage packing:
    // loanAmount and appliedAt use separate uint256 slots.
    // applicant (20 bytes) and status (1 byte) share one slot.
    struct LoanApplication {
        uint256 loanAmount;
        uint256 appliedAt;
        address applicant;
        LoanStatus status;
    }

    // The mapping key is already the loan ID.
    // Decision existence is inferred from application status.
    struct LoanDecision {
        string decision;
        uint256 timestamp;
    }

    uint256 private applicationCounter;
    address public decisionMaker;

    mapping(uint256 => LoanDecision) private loanDecisions;
    mapping(uint256 => LoanApplication) private loanApplications;
    mapping(address => uint256[]) private applicantApplications;

    event LoanDecisionRecorded(
        uint256 indexed loanId,
        string decision,
        uint256 timestamp
    );

    event LoanApplicationSubmitted(
        uint256 indexed applicationId,
        address indexed applicant,
        uint256 loanAmount,
        uint256 timestamp
    );

    event LoanApplicationStatusUpdated(
        uint256 indexed applicationId,
        LoanStatus status,
        uint256 timestamp
    );

    constructor() {
        decisionMaker = msg.sender;
    }

    function registerLoanApplication(
        uint256 _loanAmount
    ) external returns (uint256) {
        require(_loanAmount > 0, "Invalid loan amount");

        uint256 newApplicationId = ++applicationCounter;

        loanApplications[newApplicationId] = LoanApplication({
            loanAmount: _loanAmount,
            appliedAt: block.timestamp,
            applicant: msg.sender,
            status: LoanStatus.Pending
        });

        applicantApplications[msg.sender].push(newApplicationId);

        emit LoanApplicationSubmitted(
            newApplicationId,
            msg.sender,
            _loanAmount,
            block.timestamp
        );

        return newApplicationId;
    }

    function getApplicationCounter() external view returns (uint256) {
        return applicationCounter;
    }

    function getApplicantApplications(
        address _applicant
    ) external view returns (uint256[] memory) {
        require(
            _applicant != address(0),
            "Invalid applicant address"
        );

        return applicantApplications[_applicant];
    }

    function getLoanApplication(
        uint256 _applicationId
    )
        external
        view
        returns (
            uint256,
            address,
            uint256,
            LoanStatus,
            uint256
        )
    {
        require(
            applicationExists(_applicationId),
            "Loan application not found"
        );

        LoanApplication storage application =
            loanApplications[_applicationId];

        return (
            _applicationId,
            application.applicant,
            application.loanAmount,
            application.status,
            application.appliedAt
        );
    }

    function getApplicationSummary(
        uint256 _applicationId
    )
        external
        view
        returns (
            uint256 applicationId,
            address applicant,
            uint256 loanAmount,
            LoanStatus status,
            uint256 appliedAt,
            bool hasDecision
        )
    {
        require(
            applicationExists(_applicationId),
            "Loan application not found"
        );

        LoanApplication storage application =
            loanApplications[_applicationId];

        return (
            _applicationId,
            application.applicant,
            application.loanAmount,
            application.status,
            application.appliedAt,
            application.status != LoanStatus.Pending
        );
    }

    function getLoanApplicationStatus(
        uint256 _applicationId
    ) external view returns (LoanStatus) {
        require(
            applicationExists(_applicationId),
            "Loan application not found"
        );

        return loanApplications[_applicationId].status;
    }

    function applicationExists(
        uint256 _applicationId
    ) public view returns (bool) {
        return
            _applicationId > 0 &&
            _applicationId <= applicationCounter;
    }

    function decisionExists(
        uint256 _loanId
    ) public view returns (bool) {
        if (!applicationExists(_loanId)) {
            return false;
        }

        return
            loanApplications[_loanId].status != LoanStatus.Pending;
    }

    function getMyLoanApplication(
        uint256 _applicationId
    )
        external
        view
        returns (
            uint256,
            address,
            uint256,
            LoanStatus,
            uint256
        )
    {
        require(
            applicationExists(_applicationId),
            "Loan application not found"
        );

        LoanApplication storage application =
            loanApplications[_applicationId];

        require(
            application.applicant == msg.sender,
            "Not the application owner"
        );

        return (
            _applicationId,
            application.applicant,
            application.loanAmount,
            application.status,
            application.appliedAt
        );
    }

    function recordLoanDecision(
        uint256 _loanId,
        string calldata _decision
    ) external {
        require(
            msg.sender == decisionMaker,
            "Not authorized to record decision"
        );

        require(_loanId > 0, "Invalid loan ID");

        require(
            applicationExists(_loanId),
            "Loan application not found"
        );

        LoanApplication storage application =
            loanApplications[_loanId];

        require(
            application.status == LoanStatus.Pending,
            "Loan decision already recorded"
        );

        bytes32 decisionHash = keccak256(bytes(_decision));

        if (decisionHash == keccak256("Approved")) {
            application.status = LoanStatus.Approved;
        } else if (decisionHash == keccak256("Rejected")) {
            application.status = LoanStatus.Rejected;
        } else {
            revert("Invalid loan decision");
        }

        loanDecisions[_loanId] = LoanDecision({
            decision: _decision,
            timestamp: block.timestamp
        });

        emit LoanApplicationStatusUpdated(
            _loanId,
            application.status,
            block.timestamp
        );

        emit LoanDecisionRecorded(
            _loanId,
            _decision,
            block.timestamp
        );
    }

    function getLoanDecision(
        uint256 _loanId
    )
        external
        view
        returns (
            uint256,
            string memory,
            uint256
        )
    {
        require(
            decisionExists(_loanId),
            "Loan decision not found"
        );

        LoanDecision storage loan = loanDecisions[_loanId];

        return (
            _loanId,
            loan.decision,
            loan.timestamp
        );
    }
}
