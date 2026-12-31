int main(void)
{
    int data[2] = {3, 7};
    volatile unsigned unconstrained;
    return data[unconstrained];
}
