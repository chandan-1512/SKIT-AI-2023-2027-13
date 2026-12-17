
import { network } from "hardhat";

type ContractInstance = any;

interface GasResult {
  contract: string;
  deployment: bigint;
  registration: bigint;
  approval: bigint;
  rejection: bigint;
}

async function deployContract(contractName: string) {
  const { ethers } = await network.connect();

  const [owner, applicant] = await ethers.getSigners();

  const factory = await ethers.getContractFactory(contractName);
  const contract: ContractInstance = await factory.deploy();

  const deploymentReceipt = await contract.deploymentTransaction()?.wait();

  if (!deploymentReceipt) {
    throw new Error(`Deployment failed for ${contractName}`);
  }

  await contract.waitForDeployment();

  return {
    contract,
    owner,
    applicant,
    deploymentGas: deploymentReceipt.gasUsed,
  };
}

async function measureGas(contractName: string): Promise<GasResult> {
  const {
    contract,
    owner,
    applicant,
    deploymentGas,
  } = await deployContract(contractName);

  const registrationReceipt = await (
    await contract.connect(applicant).registerLoanApplication(100000)
  ).wait();

  if (!registrationReceipt) {
    throw new Error(`Registration failed for ${contractName}`);
  }

  const approvalReceipt = await (
    await contract.connect(owner).recordLoanDecision(1, "Approved")
  ).wait();

  if (!approvalReceipt) {
    throw new Error(`Approval failed for ${contractName}`);
  }

  const secondRegistrationReceipt = await (
    await contract.connect(applicant).registerLoanApplication(200000)
  ).wait();

  if (!secondRegistrationReceipt) {
    throw new Error(`Second registration failed for ${contractName}`);
  }

  const rejectionReceipt = await (
    await contract.connect(owner).recordLoanDecision(2, "Rejected")
  ).wait();

  if (!rejectionReceipt) {
    throw new Error(`Rejection failed for ${contractName}`);
  }

  return {
    contract: contractName,
    deployment: deploymentGas,
    registration: registrationReceipt.gasUsed,
    approval: approvalReceipt.gasUsed,
    rejection: rejectionReceipt.gasUsed,
  };
}

function percentageSavings(original: bigint, optimized: bigint): number {
  if (original === 0n) {
    return 0;
  }

  return (
    Number(((original - optimized) * 10000n) / original) / 100
  );
}

async function main() {
  const original = await measureGas("LoanDecisionRegistry");
  const optimized = await measureGas("LoanDecisionRegistryOptimized");

  console.log("\n========== GAS COMPARISON ==========\n");

  console.table([
    {
      Metric: "Deployment",
      Original: original.deployment.toString(),
      Optimized: optimized.deployment.toString(),
      Savings: `${percentageSavings(
        original.deployment,
        optimized.deployment
      )}%`,
    },
    {
      Metric: "Registration",
      Original: original.registration.toString(),
      Optimized: optimized.registration.toString(),
      Savings: `${percentageSavings(
        original.registration,
        optimized.registration
      )}%`,
    },
    {
      Metric: "Approval",
      Original: original.approval.toString(),
      Optimized: optimized.approval.toString(),
      Savings: `${percentageSavings(
        original.approval,
        optimized.approval
      )}%`,
    },
    {
      Metric: "Rejection",
      Original: original.rejection.toString(),
      Optimized: optimized.rejection.toString(),
      Savings: `${percentageSavings(
        original.rejection,
        optimized.rejection
      )}%`,
    },
  ]);

  console.log("\nGas comparison completed.");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
