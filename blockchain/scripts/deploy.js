const hre = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
  console.log("🚀 Deploying CharityChain to Hardhat local network...");

  const [deployer] = await hre.ethers.getSigners();
  console.log("📌 Deployer address:", deployer.address);
  console.log("💰 Deployer balance:", hre.ethers.formatEther(await hre.ethers.provider.getBalance(deployer.address)), "ETH");

  // Deploy contract
  const CharityChain = await hre.ethers.getContractFactory("CharityChain");
  const charityChain = await CharityChain.deploy();
  await charityChain.waitForDeployment();

  const contractAddress = await charityChain.getAddress();
  console.log("✅ CharityChain deployed to:", contractAddress);

  // Save contract address and ABI for backend
  const artifact = hre.artifacts.readArtifactSync("CharityChain");
  const deploymentInfo = {
    address: contractAddress,
    abi: artifact.abi,
    network: "localhost",
    chainId: 31337,
    deployedAt: new Date().toISOString(),
    deployer: deployer.address
  };

  // Write to backend config directory
  const backendDir = path.join(__dirname, "../../backend");
  if (!fs.existsSync(backendDir)) fs.mkdirSync(backendDir, { recursive: true });
  
  fs.writeFileSync(
    path.join(backendDir, "contract_deployment.json"),
    JSON.stringify(deploymentInfo, null, 2)
  );

  // Also write to frontend
  const frontendDir = path.join(__dirname, "../../frontend");
  if (!fs.existsSync(frontendDir)) fs.mkdirSync(frontendDir, { recursive: true });
  
  fs.writeFileSync(
    path.join(frontendDir, "contract_config.json"),
    JSON.stringify({ address: contractAddress, chainId: 31337, abi: artifact.abi }, null, 2)
  );

  console.log("📄 Deployment info saved to backend/contract_deployment.json");
  console.log("📄 ABI saved to frontend/contract_config.json");
  console.log("\n🎉 Deployment complete!");
  console.log("   Contract Address:", contractAddress);
  console.log("   Chain ID: 31337");
  console.log("   RPC: http://127.0.0.1:8545");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
