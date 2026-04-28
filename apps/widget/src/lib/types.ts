export type SubmissionType = "support" | "bug" | "feedback";
export type WidgetSubmissionInput = { submission_type: SubmissionType; customer_name: string; customer_email: string; subject: string; message: string; page_url: string; metadata: Record<string, string> };
export type WidgetSubmission = { id: number; submission_type: string; customer_name: string; customer_email: string; subject: string; message: string; page_url: string; metadata: Record<string, string>; created_at: string };
