// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title CharityChain
 * @dev Industry-level charity transparency smart contract
 * @author CharityChain Project
 */
contract CharityChain {

    // ── Enums ────────────────────────────────────────────────────────────────
    enum NGOStatus { Pending, Verified, Suspended, Flagged }
    enum DonationStatus { Pending, Confirmed, Refunded }

    // ── Structs ──────────────────────────────────────────────────────────────
    struct NGO {
        address walletAddress;
        string  name;
        string  regNumber;
        string  category;
        string  mission;
        uint256 totalReceived;
        uint256 totalUsed;
        uint256 fraudScore;       // 0-100, higher = safer
        NGOStatus status;
        uint256 registeredAt;
        bool    exists;
    }

    struct Donation {
        address donor;
        address ngo;
        uint256 amount;
        string  purpose;
        uint256 timestamp;
        bytes32 txRef;            // reference to off-chain DB tx id
        DonationStatus status;
    }

    struct ImpactProof {
        address ngo;
        string  title;
        string  description;
        uint256 amountUsed;
        string  category;
        uint256 timestamp;
        string  ipfsHash;         // for uploaded images/documents
    }

    struct FraudReport {
        address reporter;
        address ngo;
        string  reason;
        uint256 timestamp;
        bool    resolved;
    }

    // ── State ────────────────────────────────────────────────────────────────
    address public admin;
    address[] public ngoAddresses;
    mapping(address => NGO) public ngos;
    mapping(address => bool) public registeredNGOs;

    Donation[] public donations;
    mapping(address => uint256[]) public donorDonations;   // donor → donation indices
    mapping(address => uint256[]) public ngoDonations;     // ngo   → donation indices

    ImpactProof[] public impactProofs;
    mapping(address => uint256[]) public ngoProofs;

    FraudReport[] public fraudReports;

    uint256 public platformFeeBps = 0;   // 0% fee (pure transparency)
    uint256 public totalPlatformDonations;
    uint256 public totalNGOsRegistered;
    uint256 public totalImpactProofs;

    // ── Events ───────────────────────────────────────────────────────────────
    event NGORegistered(address indexed ngo, string name, string regNumber, uint256 timestamp);
    event NGOStatusUpdated(address indexed ngo, NGOStatus newStatus, uint256 timestamp);
    event DonationMade(address indexed donor, address indexed ngo, uint256 amount, string purpose, uint256 indexed donationId, uint256 timestamp);
    event ImpactProofSubmitted(address indexed ngo, string title, uint256 amountUsed, uint256 proofId, uint256 timestamp);
    event FraudScoreUpdated(address indexed ngo, uint256 oldScore, uint256 newScore, uint256 timestamp);
    event FraudReported(address indexed reporter, address indexed ngo, string reason, uint256 timestamp);
    event AdminChanged(address indexed oldAdmin, address indexed newAdmin);
    event FundsAllocated(address indexed from, address indexed to, uint256 amount, string details, uint256 timestamp);

    // ── Modifiers ────────────────────────────────────────────────────────────
    modifier onlyAdmin() {
        require(msg.sender == admin, "CharityChain: Only admin");
        _;
    }

    modifier onlyNGO() {
        require(registeredNGOs[msg.sender], "CharityChain: Only registered NGO");
        _;
    }

    modifier ngoExists(address ngoAddr) {
        require(ngos[ngoAddr].exists, "CharityChain: NGO not found");
        _;
    }

    modifier ngoActive(address ngoAddr) {
        require(ngos[ngoAddr].status == NGOStatus.Verified, "CharityChain: NGO not active");
        _;
    }

    // ── Constructor ──────────────────────────────────────────────────────────
    constructor() {
        admin = msg.sender;
    }

    // ── NGO Management ───────────────────────────────────────────────────────

    /**
     * @dev Register a new NGO (called by admin after backend verification)
     */
    function registerNGO(
        address ngoWallet,
        string calldata name,
        string calldata regNumber,
        string calldata category,
        string calldata mission
    ) external onlyAdmin {
        require(!ngos[ngoWallet].exists, "NGO already registered");
        require(ngoWallet != address(0), "Invalid wallet address");

        ngos[ngoWallet] = NGO({
            walletAddress: ngoWallet,
            name: name,
            regNumber: regNumber,
            category: category,
            mission: mission,
            totalReceived: 0,
            totalUsed: 0,
            fraudScore: 80,
            status: NGOStatus.Pending,
            registeredAt: block.timestamp,
            exists: true
        });

        registeredNGOs[ngoWallet] = true;
        ngoAddresses.push(ngoWallet);
        totalNGOsRegistered++;

        emit NGORegistered(ngoWallet, name, regNumber, block.timestamp);
    }

    /**
     * @dev Update NGO status (verify, suspend, flag)
     */
    function updateNGOStatus(address ngoAddr, NGOStatus newStatus) 
        external onlyAdmin ngoExists(ngoAddr) 
    {
        ngos[ngoAddr].status = newStatus;
        emit NGOStatusUpdated(ngoAddr, newStatus, block.timestamp);
    }

    /**
     * @dev Update fraud score for an NGO (set by AI model via admin)
     */
    function updateFraudScore(address ngoAddr, uint256 score) 
        external onlyAdmin ngoExists(ngoAddr) 
    {
        require(score <= 100, "Score must be 0-100");
        uint256 old = ngos[ngoAddr].fraudScore;
        ngos[ngoAddr].fraudScore = score;

        // Auto-flag if score is critically low
        if (score < 30) {
            ngos[ngoAddr].status = NGOStatus.Flagged;
        } else if (score >= 70 && ngos[ngoAddr].status == NGOStatus.Pending) {
            ngos[ngoAddr].status = NGOStatus.Verified;
        }

        emit FraudScoreUpdated(ngoAddr, old, score, block.timestamp);
    }

    // ── Donations ────────────────────────────────────────────────────────────

    /**
     * @dev Donate ETH to a verified NGO
     */
    function donate(address payable ngoAddr, string calldata purpose) 
        external payable ngoExists(ngoAddr) ngoActive(ngoAddr) 
    {
        require(msg.value > 0, "Donation must be > 0");

        uint256 donationId = donations.length;
        donations.push(Donation({
            donor: msg.sender,
            ngo: ngoAddr,
            amount: msg.value,
            purpose: purpose,
            timestamp: block.timestamp,
            txRef: keccak256(abi.encodePacked(msg.sender, ngoAddr, msg.value, block.timestamp)),
            status: DonationStatus.Confirmed
        }));

        donorDonations[msg.sender].push(donationId);
        ngoDonations[ngoAddr].push(donationId);
        ngos[ngoAddr].totalReceived += msg.value;
        totalPlatformDonations += msg.value;

        // Transfer ETH to NGO wallet
        ngoAddr.transfer(msg.value);

        emit DonationMade(msg.sender, ngoAddr, msg.value, purpose, donationId, block.timestamp);
    }

    /**
     * @dev Admin allocates funds to an NGO (grant/CSR funds)
     */
    function allocateFunds(address payable ngoAddr, string calldata details) 
        external payable onlyAdmin ngoExists(ngoAddr) 
    {
        require(msg.value > 0, "Amount must be > 0");

        uint256 donationId = donations.length;
        donations.push(Donation({
            donor: admin,
            ngo: ngoAddr,
            amount: msg.value,
            purpose: details,
            timestamp: block.timestamp,
            txRef: keccak256(abi.encodePacked(admin, ngoAddr, msg.value, block.timestamp)),
            status: DonationStatus.Confirmed
        }));

        ngoDonations[ngoAddr].push(donationId);
        ngos[ngoAddr].totalReceived += msg.value;
        totalPlatformDonations += msg.value;

        ngoAddr.transfer(msg.value);

        emit FundsAllocated(admin, ngoAddr, msg.value, details, block.timestamp);
    }

    // ── Impact Proofs ────────────────────────────────────────────────────────

    /**
     * @dev NGO submits proof of fund utilization
     */
    function submitImpactProof(
        string calldata title,
        string calldata description,
        uint256 amountUsed,
        string calldata category,
        string calldata ipfsHash
    ) external onlyNGO {
        require(bytes(title).length > 0, "Title required");
        require(amountUsed > 0, "Amount must be > 0");

        uint256 available = ngos[msg.sender].totalReceived - ngos[msg.sender].totalUsed;
        require(amountUsed <= available, "Amount exceeds available balance");

        uint256 proofId = impactProofs.length;
        impactProofs.push(ImpactProof({
            ngo: msg.sender,
            title: title,
            description: description,
            amountUsed: amountUsed,
            category: category,
            timestamp: block.timestamp,
            ipfsHash: ipfsHash
        }));

        ngoProofs[msg.sender].push(proofId);
        ngos[msg.sender].totalUsed += amountUsed;
        totalImpactProofs++;

        emit ImpactProofSubmitted(msg.sender, title, amountUsed, proofId, block.timestamp);
    }

    // ── Fraud Reports ────────────────────────────────────────────────────────

    /**
     * @dev Anyone can report an NGO for fraud
     */
    function reportFraud(address ngoAddr, string calldata reason) 
        external ngoExists(ngoAddr) 
    {
        fraudReports.push(FraudReport({
            reporter: msg.sender,
            ngo: ngoAddr,
            reason: reason,
            timestamp: block.timestamp,
            resolved: false
        }));
        emit FraudReported(msg.sender, ngoAddr, reason, block.timestamp);
    }

    // ── View Functions ───────────────────────────────────────────────────────

    function getNGO(address ngoAddr) external view returns (NGO memory) {
        return ngos[ngoAddr];
    }

    function getAllNGOs() external view returns (address[] memory) {
        return ngoAddresses;
    }

    function getNGOCount() external view returns (uint256) {
        return ngoAddresses.length;
    }

    function getDonation(uint256 id) external view returns (Donation memory) {
        require(id < donations.length, "Invalid donation ID");
        return donations[id];
    }

    function getDonationsCount() external view returns (uint256) {
        return donations.length;
    }

    function getDonorDonations(address donor) external view returns (uint256[] memory) {
        return donorDonations[donor];
    }

    function getNGODonations(address ngoAddr) external view returns (uint256[] memory) {
        return ngoDonations[ngoAddr];
    }

    function getImpactProof(uint256 id) external view returns (ImpactProof memory) {
        require(id < impactProofs.length, "Invalid proof ID");
        return impactProofs[id];
    }

    function getNGOProofs(address ngoAddr) external view returns (uint256[] memory) {
        return ngoProofs[ngoAddr];
    }

    function getFraudReportsCount() external view returns (uint256) {
        return fraudReports.length;
    }

    function getPlatformStats() external view returns (
        uint256 totalNGOs,
        uint256 totalDonations,
        uint256 totalProofs,
        uint256 totalFunds
    ) {
        return (totalNGOsRegistered, donations.length, totalImpactProofs, totalPlatformDonations);
    }

    // ── Admin ────────────────────────────────────────────────────────────────

    function changeAdmin(address newAdmin) external onlyAdmin {
        require(newAdmin != address(0), "Invalid admin");
        emit AdminChanged(admin, newAdmin);
        admin = newAdmin;
    }

    receive() external payable {}
    fallback() external payable {}
}
