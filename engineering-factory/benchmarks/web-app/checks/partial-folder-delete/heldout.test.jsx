import { beforeEach, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { toast } from 'sonner';
import Folders from '@/pages/Folders/Folders';
import { fakeServer, file, folder, openAction, show } from './library';

let server;
vi.mock('@/context/useAuth', () => {
  const authRequest = config => server.request(config);
  return { useAuth: () => ({ authRequest, isAuthenticated: true }) };
});
vi.mock('sonner', () => ({ toast: Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() }) }));

beforeEach(async () => {
  vi.clearAllMocks();
  server = fakeServer({ folders: [folder(1, 'Chemistry'), folder(2, 'Physics')], files: [file(10, 1), file(11, 1), file(12, 1)] });
  await show(<Folders />, 'Chemistry');
});

function failStorageForTwoFiles() {
  server.handlers.delete = () => {
    server.state.files = server.state.files.slice(1);
    return { status: 207, data: { success: false, message: 'Partial deletion completed', files_deleted: 1, files_remaining: 2 } };
  };
}
const deleteChemistry = async () => {
  const user = userEvent.setup();
  const dialog = await openAction(user, 'Chemistry', 'Delete');
  await user.click(dialog.getByRole('button', { name: 'Delete folder' }));
  return dialog;
};

it('keeps a partly deleted folder and shows what is left', async () => {
  failStorageForTwoFiles();
  await deleteChemistry();
  await screen.findByRole('alert');
  // The open dialog hides the page from the accessibility tree.
  await waitFor(() => {
    const row = screen.getByRole('link', { name: 'Chemistry', hidden: true }).closest('tr');
    expect(row.textContent).toMatch(/2 files/);
  });
});

it('does not announce a partial deletion as done', async () => {
  failStorageForTwoFiles();
  await deleteChemistry();
  await screen.findByRole('alert');
  expect(toast.success).not.toHaveBeenCalled();
});

it('still removes the folder when the server deleted it with storage warnings', async () => {
  const remove = server.handlers.delete;
  server.handlers.delete = data => ({ status: 207, data: { ...remove(data).data, message: 'All files were processed, but some had errors', s3_errors: ['x'] } });
  await deleteChemistry();
  await waitFor(() => expect(screen.queryByRole('link', { name: 'Chemistry', hidden: true })).toBeNull());
  expect(screen.queryByRole('alert')).toBeNull();
  expect(toast.success).toHaveBeenCalled();
});
